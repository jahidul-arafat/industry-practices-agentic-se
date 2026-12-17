"""Course-wide policies the admin edits at run time (stored in the settings table, cached for a few seconds).
Everything has a safe default, so a fresh install behaves exactly like before."""
import copy
import time

from . import config

DEFAULTS = {
    'course': {'name': 'Industry Practices in Agentic Software Engineering', 'code': 'CSE-AgenticSE', 'department': 'Department of CSE, MBSTU',
               'partner': 'Orangebd', 'semester_label': '2026-27'},
    'calendar': {'weeks': 14, 'holidays': []},                 # holidays: [{"date": "2027-02-21", "name": "..."}]
    'weeks': {},                                               # "1": {"visible": true, "release": "2027-01-10"}
    'policies': {'graded_attempts': 1, 'late_penalty': 10, 'max_file_mb': 10, 'max_files': 3,
                 'allowed_ext': list(config.ALLOWED_EXT), 'timezone': config.TIMEZONE},
    'access': {'signup_open': True, 'domains': ['gmail.com', 'orangebd.com', 'mbstu.ac.bd'], 'subdomains': ['mbstu.ac.bd'],
               'auto_link_roster': True, 'session_minutes': config.SESSION_HOURS * 60},
    'ai': {'enabled': True, 'draft_only': False,
           'features': {'assess': True, 'explain': True, 'feedback': True, 'questions': True, 'similarity': True, 'digest': True, 'at_risk': True}},
    'teams': [],
    'weights_locked': False,
}
AI_FEATURES = {'assess': 'AI Assessment (scores)', 'explain': 'Explain my mistake (students)', 'feedback': 'Feedback drafts',
               'questions': 'Practice-question drafts', 'similarity': 'Similarity check', 'digest': 'AI summary in the digest',
               'at_risk': 'At-risk explanations'}
KIND_FEATURE = {'assess_answer': 'assess', 'assess_submission': 'assess', 'explain': 'explain', 'draft_feedback': 'feedback',
                'questions': 'questions', 'similarity': 'similarity', 'digest': 'digest', 'at_risk': 'at_risk', 'batch': 'assess'}
NGINX_BODY_MB = 35          # client_max_body_size on the server; uploads per submission must fit under it
UPLOAD_BUDGET_MB = 32       # leaves room for the form itself
_cache = {}


def _db():
    from .db import SessionLocal
    return SessionLocal()


def get(key, db=None):
    hit = _cache.get(key)
    if hit and hit[0] > time.time():
        return copy.deepcopy(hit[1])
    own = db is None
    db = db or _db()
    try:
        from .models import Setting
        row = db.get(Setting, key)
        value = row.value if row else None
    except Exception:
        value = None
    finally:
        if own:
            db.close()
    default = copy.deepcopy(DEFAULTS.get(key))
    if isinstance(default, dict) and isinstance(value, dict):
        default.update(value)
        value = default
    elif value is None:
        value = default
    _cache[key] = (time.time() + 5, value)
    return copy.deepcopy(value)


def put(db, key, value, user=None):
    from . import settings
    settings.put(db, key, value, user)
    _cache.pop(key, None)


def clear():
    _cache.clear()


# ---------------- convenience ----------------

def max_file_bytes():
    return int(get('policies')['max_file_mb']) * 1024 * 1024


def max_files():
    return int(get('policies')['max_files'])


def allowed_ext():
    return tuple(get('policies')['allowed_ext'])


def timezone():
    return get('policies').get('timezone') or config.TIMEZONE


def email_allowed(email):
    import re
    email = (email or '').strip().lower()
    m = re.fullmatch(r'[a-z0-9._%+-]+@([a-z0-9-]+(?:\.[a-z0-9-]+)+)', email)
    if not m:
        return False
    dom, acc = m.group(1), get('access')
    if dom in acc['domains']:
        return True
    return any(dom.endswith('.' + d) for d in acc.get('subdomains', []))


def ai_on(feature=None):
    if not config.ai_configured():
        return False
    a = get('ai')
    return bool(a.get('enabled')) and (feature is None or bool(a['features'].get(feature, True)))


def week_open(week, today=None):
    """Students see a week when it is not hidden and its release date (if any) has come."""
    from datetime import date
    w = get('weeks').get(str(week)) or {}
    if w.get('visible') is False:
        return False
    rel = w.get('release')
    if rel:
        from .web import now_local
        return (today or now_local().date()) >= date.fromisoformat(rel)
    return True


def is_owner(user):
    return bool(user and config.OWNER_ADMIN_EMAIL and (user.email or '').lower() == config.OWNER_ADMIN_EMAIL)
