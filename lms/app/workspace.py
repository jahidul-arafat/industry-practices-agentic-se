"""Team workspace (2.2): team meetings (agenda, attendance, minutes, action items) and lightweight team tasks.

Every rule is checked here; pages only show the outcome. All records belong to one course (cid()) and one team; a student
only ever reaches records of their own team. Action items written in the minutes ARE team tasks (meeting_id set): each row
of the minutes form carries the id of its task, so saving the minutes again updates that task instead of adding another.
Minutes use optimistic concurrency: the form carries the meeting's version; a save made from an older version is refused.
"""
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .ctx import course_id as cid
from .models import CourseMember, Meeting, TeamTask, User, now

MODES = {'online': 'Online', 'in_person': 'In person', 'hybrid': 'Hybrid'}
ATTENDANCE = {'present': 'Present', 'absent': 'Absent', 'apology': 'Apology sent'}
MINUTES_KEYS = ('summary', 'decisions', 'issues', 'next')
STATUSES = {'todo': 'To do', 'in_progress': 'In progress', 'review': 'Under review', 'done': 'Done'}
MAX_ITEMS = 10


class WorkspaceError(Exception):
    """A rule stopped the action; the text is shown to the user."""


class Conflict(Exception):
    """A teammate saved newer minutes since this form was loaded."""


def _text(value, limit):
    return (value or '').strip()[:limit]


def member_ids(db, team):
    return {uid for uid in db.scalars(select(CourseMember.user_id).join(User, User.id == CourseMember.user_id).where(
        CourseMember.course_id == cid(), CourseMember.role == 'student', CourseMember.active.is_(True), CourseMember.team == team,
        User.active.is_(True)))}


def _teammate(db, team, value, what):
    """'' -> None; otherwise the id of a member of the team."""
    value = (str(value) if value is not None else '').strip()
    if not value:
        return None
    try:
        uid = int(value)
    except ValueError:
        raise WorkspaceError(f'Choose the {what} from your teammates.')
    if uid not in member_ids(db, team):
        raise WorkspaceError(f'Choose the {what} from your teammates.')
    return uid


def parse_due(text):
    """A date (YYYY-MM-DD) means the end of that day in course time."""
    text = (text or '').strip()
    if not text:
        return None
    from .web import parse_local
    d = parse_local(text if 'T' in text else text + 'T23:59')
    if d is None:
        raise WorkspaceError('A due date is not a valid date.')
    return d


def due_input(d):
    if not d:
        return ''
    from .web import tz
    return d.astimezone(tz()).strftime('%Y-%m-%d')


# ---------------- meetings ----------------

def meetings(db, team):
    return list(db.scalars(select(Meeting).where(Meeting.course_id == cid(), Meeting.team == team)
                           .order_by(Meeting.starts_at.desc().nulls_first(), Meeting.id.desc())))


def is_upcoming(m, t=None):
    if m.status != 'scheduled':
        return False
    if m.starts_at is None:
        return True
    return m.starts_at + timedelta(minutes=m.duration_min or 60) >= (t or now())


def get_meeting(db, team, mid, lock=False):
    """The meeting of this course and team, or None (callers answer 404)."""
    q = select(Meeting).where(Meeting.id == mid, Meeting.course_id == cid(), Meeting.team == team)
    if lock:
        q = q.with_for_update()
    return db.scalar(q)


def _meeting_fields(db, team, title, starts_at, duration, mode, location, agenda, facilitator, recorder):
    title = _text(title, 200)
    if not title:
        raise WorkspaceError('Give the meeting a title.')
    start = None
    if (starts_at or '').strip():
        from .web import parse_local
        start = parse_local(starts_at)
        if start is None:
            raise WorkspaceError('The date and time are not valid.')
    dur = None
    if str(duration or '').strip():
        try:
            dur = int(duration)
            assert 5 <= dur <= 600
        except (ValueError, AssertionError):
            raise WorkspaceError('The duration must be between 5 and 600 minutes.')
    if mode not in MODES:
        raise WorkspaceError('Choose online, in person or hybrid.')
    return dict(title=title, starts_at=start, duration_min=dur, mode=mode, location=_text(location, 300) or None,
                agenda=_text(agenda, 10000), facilitator_id=_teammate(db, team, facilitator, 'facilitator'),
                recorder_id=_teammate(db, team, recorder, 'recorder'))


def create_meeting(db, user, team, **form):
    m = Meeting(course_id=cid(), team=team, created_by=user.id, status='scheduled', attendance={}, minutes={},
                minutes_status='none', version=0, **_meeting_fields(db, team, **form))
    db.add(m)
    db.flush()
    return m


def _need_open(m):
    if m.minutes_status == 'submitted':
        raise WorkspaceError('The minutes of this meeting were submitted; the record can no longer be changed.')


def cancel_meeting(db, user, m):
    _need_open(m)
    if m.status == 'cancelled':
        raise WorkspaceError('This meeting is already cancelled.')
    m.status, m.updated_at, m.version = 'cancelled', now(), m.version + 1


def reschedule_meeting(db, user, m, starts_at):
    _need_open(m)
    from .web import parse_local
    start = parse_local(starts_at)
    if start is None:
        raise WorkspaceError('Choose the new date and time.')
    before = m.starts_at
    m.starts_at, m.status, m.updated_at, m.version = start, 'scheduled', now(), m.version + 1
    return before


def action_items(db, m):
    return list(db.scalars(select(TeamTask).where(TeamTask.course_id == cid(), TeamTask.team == m.team, TeamTask.meeting_id == m.id)
                           .order_by(TeamTask.id)))


def form_state(db, m):
    """What the minutes form shows for the stored record: attendance, minutes, and up to MAX_ITEMS action-item rows."""
    items = [{'id': str(t.id), 'title': t.title, 'assignee': str(t.assignee_id or ''), 'due': due_input(t.due_at), 'status': t.status}
             for t in action_items(db, m)]
    return {'attendance': {str(k): v for k, v in (m.attendance or {}).items()},
            'minutes': {k: (m.minutes or {}).get(k, '') for k in MINUTES_KEYS}, 'items': pad(items)}


def pad(items):
    return items + [{'id': '', 'title': '', 'assignee': '', 'due': '', 'status': ''} for _ in range(MAX_ITEMS - len(items))]


def posted_state(attendance, minutes, items):
    return {'attendance': {str(k): v for k, v in attendance.items()}, 'minutes': {k: minutes.get(k, '') for k in MINUTES_KEYS},
            'items': pad([dict(i, status='') for i in items][:MAX_ITEMS])}


def save_minutes(db, user, m, version, attendance, minutes, items, submit):
    """attendance {user id: state}, minutes {key: text}, items [{id, title, assignee, due}]. Returns (created, updated) tasks.
    Nothing changes unless everything is valid; a stale version raises Conflict."""
    _need_open(m)
    if m.status == 'cancelled':
        raise WorkspaceError('This meeting was cancelled. Reschedule it before you record minutes.')
    if version != m.version:
        raise Conflict()
    ids = member_ids(db, m.team)
    att = {}
    for uid, state in attendance.items():
        try:
            uid = int(uid)
        except (TypeError, ValueError):
            continue
        if uid in ids and state in ATTENDANCE:
            att[str(uid)] = state
    mins = {k: _text(minutes.get(k), 10000) for k in MINUTES_KEYS}
    existing = {t.id: t for t in action_items(db, m)}
    plan_new, plan_upd = [], []
    for row in items[:MAX_ITEMS]:
        title = _text(row.get('title'), 200)
        rid = (row.get('id') or '').strip()
        task = existing.get(int(rid)) if rid.isdigit() else None
        if not title:
            continue                         # an empty row adds nothing; an existing task is kept as it is
        vals = dict(title=title, assignee_id=_teammate(db, m.team, row.get('assignee'), 'person responsible'),
                    due_at=parse_due(row.get('due')))
        (plan_upd.append((task, vals)) if task is not None else plan_new.append(vals))
    if len(existing) + len(plan_new) > MAX_ITEMS:
        raise WorkspaceError(f'A meeting can have at most {MAX_ITEMS} action items.')
    if submit and not mins['summary']:
        raise WorkspaceError('Write a short summary before you submit the minutes.')
    t = now()
    created, updated = [], []
    for vals in plan_new:
        task = TeamTask(course_id=cid(), team=m.team, meeting_id=m.id, status='todo', description=f'Action item from "{m.title}"',
                        created_by=user.id, created_at=t, updated_at=t, **vals)
        db.add(task)
        created.append(task)
    for task, vals in plan_upd:
        if any(getattr(task, k) != v for k, v in vals.items()):
            for k, v in vals.items():
                setattr(task, k, v)
            task.updated_at = t
            updated.append(task)
    mins['saved_by'], mins['saved_at'] = user.id, t.isoformat()
    if submit:
        mins['submitted_by'], mins['submitted_at'] = user.id, t.isoformat()
    m.attendance, m.minutes = att, mins
    m.minutes_status = 'submitted' if submit else 'draft'
    m.status = 'held'
    m.version, m.updated_at = m.version + 1, t
    db.flush()
    return created, updated


# ---------------- tasks ----------------

def tasks(db, team, assignee_id=None):
    q = select(TeamTask).where(TeamTask.course_id == cid(), TeamTask.team == team)
    if assignee_id:
        q = q.where(TeamTask.assignee_id == assignee_id)
    return list(db.scalars(q.order_by(TeamTask.due_at.asc().nulls_last(), TeamTask.id)))


def get_task(db, team, tid):
    return db.scalar(select(TeamTask).where(TeamTask.id == tid, TeamTask.course_id == cid(), TeamTask.team == team))


def create_task(db, user, team, title, description='', assignee='', due=''):
    title = _text(title, 200)
    if not title:
        raise WorkspaceError('Give the task a title.')
    t = now()
    task = TeamTask(course_id=cid(), team=team, title=title, description=_text(description, 2000),
                    assignee_id=_teammate(db, team, assignee, 'person responsible'), due_at=parse_due(due), status='todo',
                    created_by=user.id, created_at=t, updated_at=t)
    db.add(task)
    db.flush()
    return task


def update_task(db, user, task, title=None, description=None, assignee=None, due=None, status=None):
    """Only the fields given change. Returns {field: [before, after]} of what changed."""
    vals = {}
    if title is not None:
        vals['title'] = _text(title, 200)
        if not vals['title']:
            raise WorkspaceError('A task needs a title.')
    if description is not None:
        vals['description'] = _text(description, 2000)
    if assignee is not None:
        vals['assignee_id'] = _teammate(db, task.team, assignee, 'person responsible')
    if due is not None:
        vals['due_at'] = parse_due(due)
    if status is not None:
        if status not in STATUSES:
            raise WorkspaceError('Choose a status from the list.')
        vals['status'] = status
    changed = {}
    for k, v in vals.items():
        if getattr(task, k) != v:
            before = getattr(task, k)
            changed[k] = [before.isoformat() if isinstance(before, datetime) else before, v.isoformat() if isinstance(v, datetime) else v]
            setattr(task, k, v)
    if changed:
        task.updated_at = now()
    return changed


# ---------------- members and team roles ----------------

def roster(db, team):
    """[(user, team_role)] of the team."""
    return list(db.execute(select(User, CourseMember.team_role).join(CourseMember, CourseMember.user_id == User.id).where(
        CourseMember.course_id == cid(), CourseMember.role == 'student', CourseMember.active.is_(True), CourseMember.team == team,
        User.active.is_(True)).order_by(User.full_name)).all())


def course_roles():
    from . import policy
    return [r for r in (policy.get('team_rules').get('roles') or []) if r]


def set_own_role(db, user, role):
    role = ' '.join((role or '').split())
    allowed = course_roles()
    if allowed and role and role not in allowed:
        raise WorkspaceError('Choose a role from the course list.')
    if len(role) > 60:
        raise WorkspaceError('Keep the role under 60 characters.')
    m = db.scalar(select(CourseMember).where(CourseMember.course_id == cid(), CourseMember.user_id == user.id,
                                             CourseMember.role == 'student', CourseMember.active.is_(True)))
    if m is None or not m.team:
        raise WorkspaceError('Join a team first.')
    before, m.team_role = m.team_role, role or None
    return before, m.team_role


# ---------------- teachers ----------------

def summary(db):
    """Per team: meetings held, minutes submitted, held meetings without submitted minutes, open action items, last meeting."""
    from . import teams
    rows = {}
    names = list(teams.names(db))
    for n in db.scalars(select(Meeting.team).where(Meeting.course_id == cid()).distinct()):
        if n not in names:
            names.append(n)
    for n in names:
        rows[n] = {'team': n, 'held': 0, 'submitted': 0, 'missing': 0, 'scheduled': 0, 'open_items': 0, 'open_tasks': 0, 'last': None}
    t = now()
    for m in db.scalars(select(Meeting).where(Meeting.course_id == cid())):
        r = rows[m.team]
        if m.status == 'held':
            r['held'] += 1
            if m.minutes_status != 'submitted':
                r['missing'] += 1
        elif m.status == 'scheduled' and is_upcoming(m, t):
            r['scheduled'] += 1
        if m.minutes_status == 'submitted':
            r['submitted'] += 1
        if m.status == 'held' and m.starts_at and (r['last'] is None or m.starts_at > r['last']):
            r['last'] = m.starts_at
    for team, linked, n in db.execute(select(TeamTask.team, TeamTask.meeting_id.is_not(None), func.count()).where(
            TeamTask.course_id == cid(), TeamTask.status != 'done').group_by(TeamTask.team, TeamTask.meeting_id.is_not(None))):
        r = rows.setdefault(team, {'team': team, 'held': 0, 'submitted': 0, 'missing': 0, 'scheduled': 0, 'open_items': 0,
                                   'open_tasks': 0, 'last': None})
        r['open_tasks'] += n
        if linked:
            r['open_items'] += n
    return sorted(rows.values(), key=lambda r: r['team'].lower())
