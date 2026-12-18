"""Layer 2: the one gateway every AI request goes through.

run() order (fail closed at every step): the user's own enabled connection and consent -> course and assessment AI policy ->
no active graded quiz -> privacy (only minimised context; restricted data needs the course switch) -> cache (same facts =
no new request) -> duplicate guard -> zero-cost preflight from the provider's official price list -> one request, low
temperature, small output -> JSON parse -> schema + fact validation -> post-check of the reported cost -> usage record.
Anything that fails returns ok=False with a reason; the caller shows the Layer 1 text."""
import json
import time

from sqlalchemy import select

from .. import ctx
from ..models import AICache, AIConnection, AIUsage, Attempt, now
from . import prompts, schemas, vault
from .providers import ProviderError, adapter

MAX_TOKENS = {'summary': 500, 'explain': 400, 'chat': 700, 'rubric': 900}
FEATURES = [('summary', 'Dashboard AI summary'), ('chat', 'Academic chat assistant'), ('planner', 'Study planner wording'),
            ('explain', 'Analytics explanation'), ('content', 'Course content explanation'), ('rubric', 'Grading suggestions (staff)')]
COURSE_SWITCHES = {'summary': 'summaries', 'chat': 'chat', 'explain': 'analytics_explain', 'planner': 'planner', 'content': 'chat',
                   'rubric': 'external_grading'}
_inflight = {}

FAIL_TEXT = {
    'not_connected': 'No personal AI provider is connected.',
    'disabled': 'Your personal AI is switched off.',
    'feature_off': 'This AI feature is switched off in your AI settings.',
    'course_policy': 'AI help is not allowed for this in this course.',
    'quiz_active': 'AI help is paused while you have a graded quiz attempt open.',
    'privacy': 'This would send restricted academic data to an outside provider, which this course does not allow.',
    'unverified': 'This AI operation cannot currently be verified as free. Your built-in LMS assistance remains available.',
    'quota': 'Your AI provider\'s free usage allowance is currently unavailable. Your built-in recommendations, deadlines and progress tracking are still available.',
    'auth': 'Your AI provider did not accept the key. Connect it again in AI settings.',
    'unavailable': 'AI provider temporarily unavailable. Your built-in summary is ready.',
    'timeout': 'The AI provider did not answer in time. Your built-in summary is ready.',
    'invalid_output': 'The AI reply did not pass the LMS checks, so the built-in text is shown.',
    'charged': 'The provider reported a charge, so personal AI was switched off. Nothing more will be sent.',
    'busy': 'An identical request is already running.',
    'consent': 'The data-sharing notice for personal AI changed. Confirm it in AI settings to use your AI again; the built-in assistant works meanwhile.',
    'model_busy': 'Your free model is busy at its provider right now. Try again in a minute, or choose another free model in AI settings. Your built-in summary is ready.',
    'vault': 'Personal AI keys cannot be used on this server yet.',
    'blocked': 'This provider or endpoint is not allowed.',
    'model': 'The selected model is not available any more. Choose another free model in AI settings.',
}


def connection(db, user):
    return db.scalar(select(AIConnection).where(AIConnection.user_id == user.id))


CONSENT_VERSION = 2       # 2.5.4: free models' providers may log or use prompts (restricted records are never sent)


def consent_current(c):
    return bool(c and c.consent_at and (c.features or {}).get('_consent') == CONSENT_VERSION)


def ready(db, user, feature):
    """(True, conn) if a request may be attempted at all; else (False, reason). No network."""
    c = connection(db, user)
    if not c or not c.key_enc or not c.model or not c.consent_at:
        return False, 'not_connected'
    if not consent_current(c):
        return False, 'consent'
    if not c.enabled:
        return False, 'disabled'
    if c.features is not None and feature in dict(FEATURES) and not c.features.get(feature, True):
        return False, 'feature_off'
    return True, c


def course_policy(db, course_id, feature, task=None):
    """Course switches (Course setup) and the assessment-level policy. The institution switch is policy 'course_ai'."""
    from .. import policy
    if course_id is None:
        return True
    with ctx.using(course_id):
        p = policy.get('ai_assistant') or {}
    if not p.get('enabled', True):
        return False
    sw = COURSE_SWITCHES.get(feature)
    if sw and not p.get(sw, sw != 'external_grading'):
        return False
    if task is not None and getattr(task, 'ai_policy', 'course') == 'prohibited' and feature in ('chat', 'content'):
        return False
    return True


def quiz_active(db, user):
    """A graded quiz attempt is open (time not up): no AI help at all (enforced here, in the backend)."""
    from .. import logic
    from ..models import Quiz
    for a in db.scalars(select(Attempt).join(Quiz, Quiz.id == Attempt.quiz_id)
                        .where(Attempt.user_id == user.id, Attempt.status == 'in_progress', Quiz.kind == 'graded')):
        if not logic.time_up(a):
            return True
    return False


def _record(db, user, course_id, conn, feature, outcome, cost_status, t0, usage=None, model=None):
    u = usage or {}
    db.add(AIUsage(user_id=user.id, course_id=course_id, provider=conn.provider if conn else 'none', model=model or (conn.model if conn else None),
                   feature=feature, ok=outcome == 'ok', outcome=outcome, in_tokens=u.get('in'), out_tokens=u.get('out'),
                   cost_status=cost_status, reported_cost=None if u.get('cost') is None else str(u.get('cost'))[:20],
                   duration_ms=int((time.time() - t0) * 1000)))


def run(db, user, feature, course_id, role, context, ids=(), request='', criteria=None, restricted=False, task=None, use_cache=True):
    """Returns {ok, data, reason, text, model, cost_status, cached}. Never raises for provider problems."""
    from .engine import data_version
    t0 = time.time()
    ok, c = ready(db, user, feature)
    if not ok:
        return {'ok': False, 'reason': c, 'text': FAIL_TEXT[c]}
    if not course_policy(db, course_id, feature, task):
        return {'ok': False, 'reason': 'course_policy', 'text': FAIL_TEXT['course_policy']}
    if role == 'STUDENT' and quiz_active(db, user):
        return {'ok': False, 'reason': 'quiz_active', 'text': FAIL_TEXT['quiz_active']}
    if restricted and not course_policy(db, course_id, 'rubric'):
        return {'ok': False, 'reason': 'privacy', 'text': FAIL_TEXT['privacy']}
    version = data_version({'f': feature, 'ctx': context, 'req': request, 'lang': c.language, 'model': c.model, 'p': prompts.VERSION})
    if use_cache:
        hit = db.scalar(select(AICache).where(AICache.user_id == user.id, AICache.course_id == course_id, AICache.feature == feature,
                                              AICache.version == version))
        if hit:
            return {'ok': True, 'data': hit.payload, 'model': hit.model, 'cost_status': 'cached', 'cached': True, 'at': hit.created_at}
    key_ = (user.id, feature, version)
    if _inflight.get(key_, 0) > time.time() - 60:
        return {'ok': False, 'reason': 'busy', 'text': FAIL_TEXT['busy']}
    _inflight[key_] = time.time()
    try:
        try:
            ad = adapter(c, db)
            secret = vault.open_(c.key_enc, user.id)
        except vault.VaultUnavailable:
            return {'ok': False, 'reason': 'vault', 'text': FAIL_TEXT['vault']}
        except ProviderError:
            return {'ok': False, 'reason': 'blocked', 'text': FAIL_TEXT['blocked']}
        try:
            free, cost_status, evidence = ad.zero_cost(secret, c.model)
        except ProviderError as e:
            _record(db, user, course_id, c, feature, 'blocked_unverified', 'unknown', t0)
            db.commit()
            return {'ok': False, 'reason': 'unverified', 'text': FAIL_TEXT['unverified'], 'detail': vault.redact(str(e), secret)}
        if not free:
            _record(db, user, course_id, c, feature, 'blocked_paid', 'blocked', t0)
            db.commit()
            return {'ok': False, 'reason': 'unverified', 'text': FAIL_TEXT['unverified'], 'detail': evidence}
        schema = schemas.BY_FEATURE[feature if feature in schemas.BY_FEATURE else 'chat']
        system, prompt = prompts.compose(feature if feature in prompts.FEATURE else 'chat', role, context, schema, request, c.language)
        used = c.model
        try:
            if hasattr(ad, 'generate_free'):
                listed = [m['id'] for m in ((c.price or {}).get('models') or [])]
                order = [c.model, (c.price or {}).get('last_ok')] + listed

                def attempt(m, kind, u):                       # every attempt is recorded (not the prompt or the answer)
                    if kind != 'ok':
                        db.add(AIUsage(user_id=user.id, course_id=course_id, provider=c.provider, model=m, feature=feature, ok=False,
                                       outcome={'busy': 'model_busy', 'empty': 'empty_reply'}.get(kind, kind), cost_status='none'))
                # restricted data (submissions, one student's analytics) never go to a provider that may keep prompts
                text, usage, used = ad.generate_free(secret, order, system, prompt, schema, MAX_TOKENS.get(feature, 500), attempt,
                                                     allow_training=not restricted)
            else:
                text, usage = ad.generate(secret, c.model, system, prompt, schema, MAX_TOKENS.get(feature, 500))
        except ProviderError as e:
            reason = {'auth': 'auth', 'quota': 'quota', 'timeout': 'timeout', 'model': 'model', 'blocked': 'blocked', 'busy': 'model_busy',
                      'empty': 'model_busy', 'policy': 'model_busy'}.get(e.kind, 'unavailable')
            if not hasattr(ad, 'generate_free'):
                _record(db, user, course_id, c, feature, reason, 'none' if reason != 'quota' else 'quota', t0)
            if reason in ('auth', 'model', 'quota'):
                c.status = {'auth': 'invalid', 'model': 'model', 'quota': 'quota'}[reason]
                c.last_error = vault.redact(str(e), secret)[:300]
            db.commit()
            return {'ok': False, 'reason': reason, 'text': FAIL_TEXT[reason]}
        reported = usage.get('cost')
        if reported not in (None, '', 0, '0'):
            try:
                charged = float(reported) > 0
            except (TypeError, ValueError):
                charged = True
            if charged:                                         # belt and braces: stop everything for this user
                c.enabled = False
                c.status = 'error'
                c.last_error = f'The provider reported a cost of {reported}; personal AI was switched off.'
                _record(db, user, course_id, c, feature, 'charged', 'charged', t0, usage, model=used)
                db.commit()
                return {'ok': False, 'reason': 'charged', 'text': FAIL_TEXT['charged']}
        if cost_status == 'priced_zero' and reported is not None:
            cost_status = 'verified_zero'                       # $0 in the price list AND $0 reported for this request
        from ..ai import parse_json
        try:
            data = parse_json(text)
        except Exception:
            data = None
        clean, problems = schemas.validate(feature if feature in schemas.BY_FEATURE else 'chat', data, context, ids, criteria)
        if clean is None:
            _record(db, user, course_id, c, feature, 'invalid_output', cost_status, t0, usage, model=used)
            db.commit()
            return {'ok': False, 'reason': 'invalid_output', 'text': FAIL_TEXT['invalid_output'], 'problems': problems}
        clean['_problems'] = problems
        _record(db, user, course_id, c, feature, 'ok', cost_status, t0, usage, model=used)
        if used != c.model or (c.price or {}).get('last_ok') != used:
            c.price = dict(c.price or {}, last_ok=used)          # prefer a model that recently answered
        if c.status != 'connected':
            c.status, c.last_error = 'connected', None
        if use_cache:
            db.add(AICache(user_id=user.id, course_id=course_id, feature=feature, version=version, payload=clean, model=c.model))
        db.commit()
        return {'ok': True, 'data': clean, 'model': used, 'cost_status': cost_status, 'cached': False, 'at': now()}
    finally:
        _inflight.pop(key_, None)
