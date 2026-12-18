"""Live provider test (Master Prompt 05 §34), run by the operator AFTER the account owner has connected their own key in
the LMS (My AI assistant). The key is read only from that user's encrypted connection, never from a file or the command
line, and never printed.

    docker compose exec -T app python tools/ai_live_test.py <username> [second_free_model_id]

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


def one(ad, key, models, feature, ctx, ids=(), criteria=None, req='', allow_training=False):
    """models: the model to use, or a list (the chosen one first, then at most 2 other verified-free ones, as the gateway does)."""
    schema = schemas.BY_FEATURE[feature]
    system, user = prompts.compose(feature, 'STUDENT' if feature != 'rubric' else 'FACULTY', ctx, schema, req)
    t0 = time.time()
    attempts = []
    try:
        text, usage, model = ad.generate_free(key, models if isinstance(models, list) else [models], system, user, schema,
                                              400 if feature != 'rubric' else 700, lambda m, k, u: attempts.append((m, k)),
                                              allow_training=allow_training)
    except PR.ProviderError as e:
        return {'feature': feature, 'ok': False, 'error': f'{e.kind}: {vault.redact(str(e), key)}', 'attempts': attempts}
    try:
        from app.ai import parse_json
        data = parse_json(text)
    except Exception:
        data = None
    clean, problems = schemas.validate(feature, data, ctx, ids, criteria)
    out = {'feature': feature, 'ok': clean is not None, 'model': model, 'attempts': attempts, 'secs': round(time.time() - t0, 1),
           'usage': usage, 'problems': problems, 'validated': clean}
    if feature == 'rubric' and clean:
        out['total'] = sum(c['mark'] for c in clean['criteria'])
    return out


def main(username, second=None):
    db = SessionLocal()
    u = db.query(User).filter_by(username=username).one()
    c = db.query(AIConnection).filter_by(user_id=u.id).one()
    assert c.provider == 'openrouter', 'the live test is for OpenRouter'
    key = vault.open_(c.key_enc, u.id)
    ad = PR.OpenRouter()
    report = {'provider': 'OpenRouter', 'user': username, 'auth': 'personal API key (entered by its owner in the LMS)',
              'key_before': ad.check(key)['quota'], 'runs': []}
    listed = [m['id'] for m in ((c.price or {}).get('models') or [])]
    for model in [c.model] + ([second] if second else []):
        free, status, evidence = ad.zero_cost(key, model)
        run = {'model': model, 'preflight': {'free': free, 'status': status, 'evidence': evidence}}
        if not free:
            run['skipped'] = 'not verifiably free: no request sent'
        else:
            # B may move on to at most 2 other verified-free models (busy or empty reply); C and D then use the model that answered
            # summary and chat are unrestricted (free providers may keep prompts); the rubric is restricted: data_collection deny
            run['B'] = one(ad, key, [model] + listed, 'summary', TASKS, ids=['T1', 'T2'], allow_training=True)
            m2 = run['B'].get('model') or model
            if run['B']['ok'] or run['B'].get('model'):
                run['C'] = one(ad, key, m2, 'chat', SOURCE, ids=['S1'], req=SOURCE['question'], allow_training=True)
                run['D'] = one(ad, key, m2, 'rubric', {'assignment': 'Architecture', 'criteria': CRIT, 'submission': SUB, 'maxPoints': 20}, criteria=CRIT)
        report['runs'].append(run)
    report['key_after'] = ad.check(key)['quota']
    print(json.dumps(report, indent=1, default=str))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
