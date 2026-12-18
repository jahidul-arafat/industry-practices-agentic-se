"""Live provider test (Master Prompt 05 §34), run by the operator AFTER the account owner has connected their own key in
the LMS (My AI assistant). The key is read only from that user's encrypted connection, never from a file or the command
line, and never printed.

    docker compose exec -T app python tools/ai_live_test.py <username>

Preflight: the selected model must be in OpenRouter's current model list with every price item exactly 0, the request
carries no fallback and max_price 0. Then at most 3 (or 6 with a second model) requests with synthetic data only:
B structured summary, C course question, D rubric scoring (E repeats B-D on the second model). Prints JSON results
(provider-reported cost per request, tokens, validation) and the key's free-allowance counters before and after."""
import json
import sys
import time

sys.path.insert(0, '/srv')
from app.assist import prompts, providers as PR, schemas, vault          # noqa: E402
from app.db import SessionLocal                                          # noqa: E402
from app.models import AIConnection, User                                # noqa: E402

TASKS = {'role': 'STUDENT', 'tasks': [{'id': 'T1', 'title': 'Weekly Reflection', 'priority': 'HIGH', 'estimate': '15 minutes', 'due': '19 Dec 2026, 23:59'},
                                      {'id': 'T2', 'title': 'Architecture Assignment', 'priority': 'MEDIUM', 'estimate': '2 hours', 'due': '22 Dec 2026, 23:59'}]}
SOURCE = {'question': 'What must the architecture assignment include?',
          'sources': [{'id': 'S1', 'title': 'Assignment 02: System Architecture (synthetic demo)',
                       'text': 'Submit a component diagram with at least four components, a short rationale for two design decisions '
                               'with the alternatives you rejected, and how the design meets two quality attributes.'}]}
CRIT = [{'id': 'C1', 'name': 'Component diagram', 'max': 10.0, 'descriptor': 'At least four components with interfaces'},
        {'id': 'C2', 'name': 'Decisions', 'max': 6.0, 'descriptor': 'Two decisions with rejected alternatives'},
        {'id': 'C3', 'name': 'Quality attributes', 'max': 4.0, 'descriptor': 'Two quality attributes linked to the design'}]
SUB = ('Components: Web UI, Booking API, Room Service, Notification Service (REST interfaces). Decision 1: PostgreSQL rather than '
       'MongoDB because bookings need transactions. Decision 2: e-mail via a queue rather than inline, to keep the API fast. '
       'Quality: availability (stateless API behind two instances).')


class _Pin:
    """A connection-like object that pins one model (no fallback), for C and D."""
    def __init__(self, model):
        self.model, self.features = model, {'_fallback': False}


def one(db, ad, key, conn, feature, ctx, ids=(), criteria=None, req=''):
    """One request through the 2.5.6 orchestrator (Automatic: at most 3 free models in 25 s; a pinned conn: one model)."""
    from app.ai import parse_json
    from app.assist import orchestrator as O
    schema = schemas.BY_FEATURE[feature]
    system, user = prompts.compose(feature, 'STUDENT' if feature != 'rubric' else 'FACULTY', ctx, schema, req)
    attempts = []

    def check(text, usage):
        try:
            data = parse_json(text)
        except Exception:
            data = None
        return schemas.validate(feature, data, ctx, ids, criteria)
    t0 = time.time()
    try:
        clean, usage, model, problems = O.run(db, ad, key, conn, system, user, schema, 400 if feature != 'rubric' else 700, check,
                                              lambda m, k, u: attempts.append((m, k, u.get('cost') if u else None)))
    except O.AllFailed as e:
        db.commit()
        return {'feature': feature, 'ok': False, 'error': 'all candidates failed: ' + ', '.join(e.kinds), 'attempts': attempts}
    except PR.ProviderError as e:
        db.commit()
        return {'feature': feature, 'ok': False, 'error': f'{e.kind}: {vault.redact(str(e), key)}', 'attempts': attempts}
    db.commit()
    out = {'feature': feature, 'ok': True, 'model': model, 'attempts': attempts + [(model, 'ok', usage.get('cost'))],
           'secs': round(time.time() - t0, 1), 'usage': usage, 'problems': problems, 'validated': clean}
    if feature == 'rubric':
        out['total'] = sum(c['mark'] for c in clean['criteria'])
    return out


def main(username):
    db = SessionLocal()
    u = db.query(User).filter_by(username=username).one()
    c = db.query(AIConnection).filter_by(user_id=u.id).one()
    assert c.provider == 'openrouter', 'the live test is for OpenRouter'
    key = vault.open_(c.key_enc, u.id)
    ad = PR.OpenRouter()
    report = {'provider': 'OpenRouter', 'user': username, 'auth': 'personal API key (entered by its owner in the LMS)',
              'key_before': ad.check(key)['quota'], 'runs': []}
    from app.assist import orchestrator as O
    run = {'mode': 'Automatic' if c.model == 'auto' else f'pinned {c.model}',
           'candidates_now': O.candidates(db, ad, c, (report['key_before'] or {}).get('free_daily_remaining'))}
    # B: through the orchestrator (at most 3 free models); C and D: one request each on the model that answered B
    run['B'] = one(db, ad, key, c, 'summary', TASKS, ids=['T1', 'T2'])
    if run['B']['ok']:
        pin = _Pin(run['B']['model'])
        run['C'] = one(db, ad, key, pin, 'chat', SOURCE, ids=['S1'], req=SOURCE['question'])
        run['D'] = one(db, ad, key, pin, 'rubric', {'assignment': 'Architecture', 'criteria': CRIT, 'submission': SUB, 'maxPoints': 20}, criteria=CRIT)
    report['runs'].append(run)
    report['key_after'] = ad.check(key)['quota']
    print(json.dumps(report, indent=1, default=str))


if __name__ == '__main__':
    main(sys.argv[1])
