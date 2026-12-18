"""LMS-native team forming (2.1). One source of truth: a student's team is the `team` on their student membership in the
course (CourseMember.team, the same value tasks and announcements target). The course's team list (setting 'teams')
keeps names that have no members yet. Invitations and join requests live in team_invites.

Every rule is checked here; pages only show the outcome. Teachers (faculty, admin) may assign anyone at any time;
students act only while self-formation is open: on, not locked, before the deadline.
"""
import re
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import policy, settings
from .ctx import course_id as cid
from .models import CourseMember, TeamInvite, User, now

NAME = re.compile(r"[\w][\w .&'()+-]{0,58}[\w.)]?", re.UNICODE)


class TeamError(Exception):
    """A rule stopped the action; the text is shown to the user."""


def rules(db: Session | None = None):
    r = settings.get(db, 'team_rules') if db is not None else policy.get('team_rules')
    r['min_size'] = max(1, int(r.get('min_size') or 1))
    r['max_size'] = max(r['min_size'], int(r.get('max_size') or 6))
    return r


def deadline(r):
    d = r.get('deadline')
    if not d:
        return None
    try:
        from .web import tz
        x = datetime.fromisoformat(d)
        return x if x.tzinfo else x.replace(tzinfo=tz())
    except ValueError:
        return None


def formation_state(r, t=None):
    """open | off | locked | closed (deadline passed)."""
    if not r.get('self_formation'):
        return 'off'
    if r.get('locked'):
        return 'locked'
    d = deadline(r)
    if d and (t or now()) > d:
        return 'closed'
    return 'open'


STATE_TEXT = {'open': 'Open: students form their own teams', 'off': 'Teachers assign teams', 'locked': 'Locked by the teacher',
              'closed': 'Closed: the team deadline has passed'}


def _member(db, user_id):
    return db.scalar(select(CourseMember).where(CourseMember.course_id == cid(), CourseMember.user_id == user_id,
                                                CourseMember.role == 'student', CourseMember.active.is_(True)))


def team_of(db, user_id):
    m = _member(db, user_id)
    return m.team if m else None


def members(db, team):
    return list(db.scalars(select(User).join(CourseMember, CourseMember.user_id == User.id).where(
        CourseMember.course_id == cid(), CourseMember.role == 'student', CourseMember.active.is_(True), CourseMember.team == team,
        User.active.is_(True)).order_by(User.full_name)))


def names(db):
    used = {t for t in db.scalars(select(CourseMember.team).where(CourseMember.course_id == cid(), CourseMember.role == 'student',
                                                                   CourseMember.team.is_not(None)))}
    return sorted(set(settings.get(db, 'teams') or []) | used, key=str.lower)


def sizes(db):
    rows = db.execute(select(CourseMember.team, func.count()).join(User, User.id == CourseMember.user_id).where(
        CourseMember.course_id == cid(), CourseMember.role == 'student', CourseMember.active.is_(True), User.active.is_(True),
        CourseMember.team.is_not(None)).group_by(CourseMember.team)).all()
    return {t: n for t, n in rows}


def classmates_without_team(db, exclude_id=None):
    q = select(User).join(CourseMember, CourseMember.user_id == User.id).where(
        CourseMember.course_id == cid(), CourseMember.role == 'student', CourseMember.active.is_(True), CourseMember.team.is_(None),
        User.active.is_(True), User.is_preview.is_(False))
    if exclude_id:
        q = q.where(User.id != exclude_id)
    return list(db.scalars(q.order_by(User.full_name)))


def pending(db, **where):
    q = select(TeamInvite).where(TeamInvite.course_id == cid(), TeamInvite.status == 'pending')
    for k, v in where.items():
        q = q.where(getattr(TeamInvite, k) == v)
    return list(db.scalars(q.order_by(TeamInvite.created_at)))


def expire_if_closed(db):
    """Once students can no longer change teams, open invitations and requests can no longer be accepted."""
    if formation_state(rules(db)) != 'open':
        for inv in pending(db):
            inv.status, inv.answered_at = 'expired', now()


def _need_open(db):
    st = formation_state(rules(db))
    if st != 'open':
        raise TeamError({'off': 'Your teacher assigns the teams in this course.', 'locked': 'Teams are locked; ask your teacher for a change.',
                         'closed': 'The team deadline has passed; ask your teacher for a change.'}[st])


def _clean_name(name):
    name = re.sub(r'\s+', ' ', (name or '').strip())[:60]
    if not name or not NAME.fullmatch(name):
        raise TeamError('Give the team a name of 1 to 60 letters, digits, spaces or simple punctuation.')
    return name


def _set_team(db, user_id, team):
    m = _member(db, user_id)
    if m is None:
        raise TeamError('That person is not a student in this course.')
    m.team = team
    return m


def _add_name(db, name, user=None):
    t = settings.get(db, 'teams') or []
    if name not in t:
        settings.put(db, 'teams', sorted(t + [name], key=str.lower), user)


def _drop_if_empty(db, name, user=None):
    if not members(db, name):
        settings.put(db, 'teams', [x for x in (settings.get(db, 'teams') or []) if x != name], user)
        for inv in pending(db, team=name):
            inv.status, inv.answered_at = 'cancelled', now()


def _full(db, team, adding=1):
    return len(members(db, team)) + adding > rules(db)['max_size']


# ---------------- students ----------------

def create(db, user, name):
    _need_open(db)
    if team_of(db, user.id):
        raise TeamError('You are already in a team. Leave it first.')
    name = _clean_name(name)
    if any(n.lower() == name.lower() for n in names(db)):
        raise TeamError('A team with that name exists. Choose another name, or ask to join that team.')
    _add_name(db, name, user)
    _set_team(db, user.id, name)
    for inv in pending(db, to_user_id=user.id):            # you started your own team: other offers lapse
        inv.status, inv.answered_at = 'cancelled', now()
    return name


def invite(db, user, to_user_id):
    _need_open(db)
    team = team_of(db, user.id)
    if not team:
        raise TeamError('Create or join a team first.')
    target = _member(db, to_user_id)
    if target is None or to_user_id == user.id:
        raise TeamError('You can invite only classmates in this course.')
    if target.team:
        raise TeamError('That classmate is already in a team.')
    if pending(db, team=team, to_user_id=to_user_id):
        raise TeamError('You already invited that classmate.')
    if _full(db, team, 1 + len(pending(db, team=team, kind='invite'))):
        raise TeamError(f'Your team would have more than {rules(db)["max_size"]} members with the invitations already sent.')
    inv = TeamInvite(course_id=cid(), team=team, from_user_id=user.id, to_user_id=to_user_id, kind='invite')
    db.add(inv)
    db.flush()
    return inv


def request_join(db, user, team):
    _need_open(db)
    if team_of(db, user.id):
        raise TeamError('You are already in a team. Leave it first.')
    if team not in names(db) or not members(db, team):
        raise TeamError('That team does not exist.')
    if pending(db, team=team, to_user_id=user.id, kind='request'):
        raise TeamError('You already asked to join that team.')
    if _full(db, team):
        raise TeamError('That team is full.')
    inv = TeamInvite(course_id=cid(), team=team, from_user_id=user.id, to_user_id=user.id, kind='request')
    db.add(inv)
    db.flush()
    return inv


def _get_pending(db, inv_id):
    inv = db.scalar(select(TeamInvite).where(TeamInvite.id == inv_id, TeamInvite.course_id == cid()).with_for_update())
    if inv is None or inv.status != 'pending':
        raise TeamError('This invitation or request is no longer open.')
    return inv


def answer(db, user, inv_id, accept):
    """The invited student answers an invitation, or any member of the team answers a join request."""
    inv = _get_pending(db, inv_id)
    if inv.kind == 'invite' and inv.to_user_id != user.id:
        raise TeamError('This invitation is for someone else.')
    if inv.kind == 'request' and team_of(db, user.id) != inv.team:
        raise TeamError('Only members of that team can answer this request.')
    if accept:
        _need_open(db)
        joiner = inv.to_user_id
        if team_of(db, joiner):
            raise TeamError('Already in a team.' if inv.kind == 'invite' else 'That student has joined another team.')
        if _full(db, inv.team):
            raise TeamError(f'The team already has {rules(db)["max_size"]} members.')
        _set_team(db, joiner, inv.team)
        for other in pending(db, to_user_id=joiner):
            if other.id != inv.id:
                other.status, other.answered_at = 'cancelled', now()
    inv.status, inv.answered_at = ('accepted' if accept else 'declined'), now()
    return inv


def cancel(db, user, inv_id):
    inv = _get_pending(db, inv_id)
    if inv.from_user_id != user.id and not (inv.kind == 'invite' and team_of(db, user.id) == inv.team):
        raise TeamError('You can cancel only invitations from your team or your own requests.')
    inv.status, inv.answered_at = 'cancelled', now()
    return inv


def leave(db, user):
    _need_open(db)
    team = team_of(db, user.id)
    if not team:
        raise TeamError('You are not in a team.')
    _set_team(db, user.id, None)
    for inv in pending(db, from_user_id=user.id):
        inv.status, inv.answered_at = 'cancelled', now()
    _drop_if_empty(db, team, user)
    return team


# ---------------- teachers ----------------

def teacher_create(db, user, name):
    name = _clean_name(name)
    if any(n.lower() == name.lower() for n in names(db)):
        raise TeamError('A team with that name exists.')
    _add_name(db, name, user)
    return name


def teacher_assign(db, user, student_id, team):
    """Teachers may assign or move anyone, also when formation is closed or locked. Returns (before, after)."""
    team = (team or '').strip() or None
    if team is not None:
        team = _clean_name(team)
        known = {n.lower(): n for n in names(db)}
        team = known.get(team.lower(), team)
        _add_name(db, team, user)
    m = _member(db, student_id)
    if m is None:
        raise TeamError('That person is not a student in this course.')
    before = m.team
    m.team = team
    for inv in pending(db, to_user_id=student_id):
        inv.status, inv.answered_at = 'cancelled', now()
    if before and before != team:
        _drop_if_empty(db, before, user)
    return before, team


def teacher_delete(db, user, name):
    if members(db, name):
        raise TeamError('Move the members out of the team first.')
    _drop_if_empty(db, name, user)


def save_rules(db, user, self_formation, min_size, max_size, deadline_text, locked):
    try:
        mn, mx = int(min_size), int(max_size)
        assert 1 <= mn <= mx <= 50
    except (ValueError, TypeError, AssertionError):
        raise TeamError('Team sizes must be whole numbers with 1 ≤ minimum ≤ maximum ≤ 50.')
    d = (deadline_text or '').strip() or None
    if d:
        from .web import parse_local
        x = parse_local(d)
        if not x:
            raise TeamError('The deadline is not a valid date and time.')
        d = x.isoformat()
    r = {'self_formation': bool(self_formation), 'min_size': mn, 'max_size': mx, 'deadline': d, 'locked': bool(locked)}
    settings.put(db, 'team_rules', r, user)
    return r


def overview(db):
    """[(team, [members], status)] and the students without a team, for the teacher page."""
    r = rules(db)
    out = []
    for n in names(db):
        ms = members(db, n)
        status = 'too small' if len(ms) < r['min_size'] else ('over the limit' if len(ms) > r['max_size'] else 'ok')
        out.append((n, ms, status))
    return out, classmates_without_team(db)
