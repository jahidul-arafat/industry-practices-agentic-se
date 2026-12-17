"""Course settings kept in the database (edited in the portals, every change audited)."""
import copy

from sqlalchemy.orm import Session

from .models import Setting, now

# From docs/course-overview.md (Assessment). Weekly graded quizzes start at 0%: teachers may give them weight.
DEFAULT_WEIGHTS = [
    {'key': 'gate1', 'label': 'Gate 1: Problem and as-is', 'weight': 15},
    {'key': 'gate2', 'label': 'Gate 2: To-be design and prototype', 'weight': 20},
    {'key': 'gate3', 'label': 'Gate 3: Working product', 'weight': 20},
    {'key': 'gate4', 'label': 'Gate 4: Demo Day', 'weight': 25},
    {'key': 'ai_log', 'label': 'AI usage log', 'weight': 5},
    {'key': 'participation', 'label': 'Participation', 'weight': 5},
    {'key': 'individual', 'label': 'Individual (viva, Git record, peer review)', 'weight': 10},
    {'key': 'quizzes', 'label': 'Weekly graded quizzes', 'weight': 0},
]
DEFAULTS = {
    'weights': DEFAULT_WEIGHTS,
    'semester': {'start': None, 'end': None},
    'digest': {'time': '08:00', 'recipients': ['shamim@orangebd.com'], 'enabled': True, 'last_sent': None},
}


def get(db: Session, key):
    row = db.get(Setting, key)
    return copy.deepcopy(row.value) if row else copy.deepcopy(DEFAULTS.get(key))


def put(db: Session, key, value, user=None):
    row = db.get(Setting, key)
    if not row:
        row = Setting(key=key)
        db.add(row)
    row.value, row.updated_at, row.updated_by = value, now(), (user.id if user else None)


def categories(db: Session):
    """(key, label) of every weighted category, plus 'other' (not counted)."""
    return [(w['key'], w['label']) for w in get(db, 'weights')] + [('other', 'Other (not counted in the grade)')]
