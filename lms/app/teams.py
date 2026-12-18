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


def week_day_time(rule):
    """A rule such as {'week': 1, 'weekday': 4, 'time': '23:59'} (Friday of Week 1 at 23:59, course time) as a datetime, once the
    term start date is known; None until then."""
    from datetime import time as _t, timedelta
    from .forms import week_start
    from .web import tz
    try:
        ws = week_start(int(rule.get('week') or 1))
        if not ws:
            return None
        day = ws + timedelta(days=(int(rule.get('weekday', 4)) - ws.weekday()) % 7)
        hh, mm = (int(x) for x in str(rule.get('time') or '23:59').split(':'))
        return datetime.combine(day, _t(hh, mm), tzinfo=tz())
    except (TypeError, ValueError):
        return None


def deadline(r):
    d = r.get('deadline')
    if not d and r.get('deadline_rule'):
        return week_day_time(r['deadline_rule'])     # 2.4: e.g. end of Week 1, Friday 23:59 (decision d)
    if not d:
        return None
    try:
        from .web import tz
        x = datetime.fromisoformat(d)
        return x if x.tzinfo else x.replace(tzinfo=tz())
    except ValueError:
        return None


def _when(text):
    if not text:
        return None
    try:
        from .web import tz
        x = datetime.fromisoformat(text)
        return x if x.tzinfo else x.replace(tzinfo=tz())
    except ValueError:
        return None


def formation_state(r, t=None):
    """open | off | locked | closed (deadline passed) | not_open (opens later)."""
    if not r.get('self_formation') or r.get('mode') == 'teacher':
        return 'off'
    if r.get('locked'):
        return 'locked'
    t = t or now()
    o = _when(r.get('opens_at'))
    if o and t < o:
        return 'not_open'
    d = deadline(r)
    if d and t > d:
        return 'closed'
    return 'open'


STATE_TEXT = {'open': 'Open: choose a free place in a team', 'off': 'Teachers assign teams', 'locked': 'Locked by the teacher',
              'closed': 'Closed: the team deadline has passed', 'not_open': 'Not open yet'}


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


def classmates_for_invite(db, user, q=''):
    """Students in this course offering the inviter may look for, with what can be done about each. Names only: no email
    address or student ID of a classmate is ever shown. Staff preview records are left out (they are not students)."""
    mine = team_of(db, user.id)
    rows = db.execute(select(User, CourseMember.team).join(CourseMember, CourseMember.user_id == User.id).where(
        CourseMember.course_id == cid(), CourseMember.role == 'student', CourseMember.active.is_(True), User.active.is_(True),
        User.is_preview.is_(False), User.id != user.id).order_by(User.full_name)).all()
    q = (q or '').strip().lower()
    invited = {i.to_user_id for i in pending(db, team=mine, kind='invite')} if mine else set()
    out = []
    for u, team in rows:
        if q and q not in u.full_name.lower():
            continue
        if team:
            st, label = 'in_team', 'Already in a team' if team != mine else 'In your team'
        elif u.id in invited:
            st, label = 'pending', 'Invitation pending'
        else:
            st, label = 'available', 'Available'
        out.append({'id': u.id, 'name': u.full_name, 'status': st, 'label': label})
    return out


def pending(db, **where):
    q = select(TeamInvite).where(TeamInvite.course_id == cid(), TeamInvite.status == 'pending')
    for k, v in where.items():
        q = q.where(getattr(TeamInvite, k) == v)
    return list(db.scalars(q.order_by(TeamInvite.created_at)))


INVITE_DAYS = 7          # 2.3: an invitation lapses after a week, or at the team deadline if that comes first


def expire_if_closed(db):
    """Once students can no longer change teams, open invitations and requests can no longer be accepted; an invitation
    past its own expiry lapses too."""
    closed = formation_state(rules(db)) != 'open'
    t = now()
    for inv in pending(db):
        if closed or (inv.expires_at and inv.expires_at <= t):
            inv.status, inv.answered_at = 'expired', t


def _need_open(db):
    st = formation_state(rules(db))
    if st != 'open':
        raise TeamError({'off': 'Your teacher assigns the teams in this course.', 'locked': 'Teams are locked; ask your teacher for a change.',
                         'closed': 'The team deadline has passed; ask your teacher for a change.',
                         'not_open': 'Team formation has not opened yet.'}[st])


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
    """A team a STUDENT started disappears when its last member leaves. Teams a teacher made (or generated) stay, empty."""
    if name not in (rules(db).get('student_teams') or []):
        return
    if not members(db, name):
        settings.put(db, 'teams', [x for x in (settings.get(db, 'teams') or []) if x != name], user)
        for inv in pending(db, team=name):
            inv.status, inv.answered_at = 'cancelled', now()


def _full(db, team, adding=1):
    return len(members(db, team)) + adding > rules(db)['max_size']


# ---------------- students ----------------

def create(db, user, name):
    lock_course(db)
    _need_open(db)
    if not rules(db).get('allow_create', True):
        raise TeamError('In this course you choose one of the existing teams. Pick a free place below.')
    if team_of(db, user.id):
        raise TeamError('You are already in a team. Leave it first.')
    name = _clean_name(name)
    if any(n.lower() == name.lower() for n in names(db)):
        raise TeamError('A team with that name exists. Choose another name, or ask to join that team.')
    _add_name(db, name, user)
    r = rules(db)
    r['student_teams'] = sorted(set(r.get('student_teams') or []) | {name})
    settings.put(db, 'team_rules', r, user)
    _set_team(db, user.id, name)
    for inv in pending(db, to_user_id=user.id):            # you started your own team: other offers lapse
        inv.status, inv.answered_at = 'cancelled', now()
    return name


def clean_message(text):
    text = re.sub(r'[ \t]+', ' ', (text or '').strip())
    return re.sub(r'\n{3,}', '\n\n', text)[:500] or None


def invite_expiry(r=None, t=None):
    from datetime import timedelta
    t = t or now()
    e = t + timedelta(days=INVITE_DAYS)
    d = deadline(r) if r else None
    return min(e, d) if d and d > t else e


def invite(db, user, to_user_id, message=None, share_email=False):
    lock_course(db)
    _need_open(db)
    if not rules(db).get('allow_invite', True):
        raise TeamError('Invitations are turned off in this course: classmates choose a free place themselves.')
    team = team_of(db, user.id)
    if not team:
        raise TeamError('Create or join a team first.')
    if team_locked(db, team):
        raise TeamError('Your team is locked by the teacher, so it cannot take new members.')
    target = _member(db, to_user_id)
    if target is None or to_user_id == user.id:
        raise TeamError('You can invite only classmates in this course.')
    if target.team:
        raise TeamError('That classmate is already in a team.')
    if pending(db, team=team, to_user_id=to_user_id):
        raise TeamError('You already invited that classmate.')
    if _full(db, team, 1 + len(pending(db, team=team, kind='invite'))):
        raise TeamError(f'Your team would have more than {rules(db)["max_size"]} members with the invitations already sent.')
    inv = TeamInvite(course_id=cid(), team=team, from_user_id=user.id, to_user_id=to_user_id, kind='invite',
                     message=clean_message(message), expires_at=invite_expiry(rules(db)), share_email=bool(share_email))
    db.add(inv)
    db.flush()
    return inv


def request_join(db, user, team):
    lock_course(db)
    _need_open(db)
    if team_of(db, user.id):
        raise TeamError('You are already in a team. Leave it first.')
    if team not in names(db) or not members(db, team):
        raise TeamError('That team does not exist.')
    if team_locked(db, team):
        raise TeamError(f'"{team}" is locked by the teacher. Choose another team.')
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
    lock_course(db)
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
        if team_locked(db, inv.team):
            raise TeamError(f'"{inv.team}" is locked by the teacher, so it cannot take new members.')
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
    lock_course(db)
    _need_open(db)
    team = team_of(db, user.id)
    if not team:
        raise TeamError('You are not in a team.')
    if team_locked(db, team):
        raise TeamError('Your team is locked by the teacher; ask your teacher for a change.')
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
    lock_course(db)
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
    settings.put(db, 'teams', [x for x in (settings.get(db, 'teams') or []) if x != name], user)
    r = rules(db)
    r['student_teams'] = [x for x in (r.get('student_teams') or []) if x != name]
    r['locked_teams'] = [x for x in (r.get('locked_teams') or []) if x != name]
    settings.put(db, 'team_rules', r, user)
    for inv in pending(db, team=name):
        inv.status, inv.answered_at = 'cancelled', now()


def save_rules(db, user, self_formation, min_size, max_size, deadline_text, locked, mode='open', allow_create=True, allow_invite=True,
               opens_text='', show_names=False, roles_text=None):
    try:
        mn, mx = int(min_size), int(max_size)
        assert 1 <= mn <= mx <= 50
    except (ValueError, TypeError, AssertionError):
        raise TeamError('Team sizes must be whole numbers with 1 ≤ minimum ≤ maximum ≤ 50.')
    from .web import parse_local

    def when(text, what):
        text = (text or '').strip()
        if not text:
            return None
        x = parse_local(text)
        if not x:
            raise TeamError(f'The {what} is not a valid date and time.')
        return x.isoformat()
    d, o = when(deadline_text, 'deadline'), when(opens_text, 'opening time')
    if d and o and d <= o:
        raise TeamError('The deadline must be after the opening time.')
    r = rules(db)
    r.update({'self_formation': bool(self_formation), 'min_size': mn, 'max_size': mx, 'deadline': d, 'locked': bool(locked),
              'mode': mode if mode in ('open', 'invite', 'teacher') else 'open', 'allow_create': bool(allow_create),
              'allow_invite': bool(allow_invite), 'opens_at': o, 'show_names': bool(show_names)})
    if roles_text is not None:
        import re as _re
        r['roles'] = [x.strip()[:60] for x in _re.split(r'[,\n]+', roles_text) if x.strip()][:12]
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


# ---------------- 2.2: the seat matrix (open self-selection) ----------------

def lock_course(db):
    """Serialise every team change in this course (SELECT ... FOR UPDATE on the course row). Two students taking the last place,
    double clicks and two tabs all queue here, and each re-checks capacity after the lock, so a team can never go over its size."""
    from .models import Course
    db.execute(select(Course.id).where(Course.id == cid()).with_for_update())


def team_locked(db, name, r=None):
    r = r or rules(db)
    return name in (r.get('locked_teams') or [])


def alternatives(db, r=None, limit=5):
    r = r or rules(db)
    sz = sizes(db)
    free = [(n, r['max_size'] - sz.get(n, 0)) for n in names(db) if sz.get(n, 0) < r['max_size'] and not team_locked(db, n, r)]
    free.sort(key=lambda x: (-x[1] < 0, x[0].lower()))
    return free[:limit]


def join_seat(db, user, team):
    """Take a free place in `team`. Atomic: the course lock is taken first, then eligibility and capacity are checked again.
    Idempotent: joining the team you are already in succeeds without change. Returns (team, changed)."""
    lock_course(db)
    r = rules(db)
    st = formation_state(r)
    if st != 'open':
        raise TeamError({'off': 'Your teacher assigns the teams in this course.', 'locked': 'Teams are locked; ask your teacher for a change.',
                         'closed': 'The team deadline has passed; ask your teacher for a change.',
                         'not_open': 'Team formation has not opened yet.'}[st])
    if r.get('mode') not in (None, 'open'):
        raise TeamError('In this course you join a team by invitation. Create a team or accept an invitation.')
    m = _member(db, user.id)
    if m is None:
        raise TeamError('You are not a student in this course.')
    db.refresh(m)
    if team not in names(db):
        raise TeamError('That team does not exist any more.')
    if m.team == team:
        return team, False
    if m.team:
        raise TeamError(f'You are already in team "{m.team}". Leave it first if you want to change.')
    if team_locked(db, team, r):
        raise TeamError(f'"{team}" is locked by the teacher. Choose another team.')
    n = len(members(db, team))
    if n >= r['max_size']:
        alt = alternatives(db, r)
        raise TeamError(f'Sorry, "{team}" is full: its last place was just taken. '
                        + ('Teams with free places now: ' + ', '.join(f'{a} ({k} free)' for a, k in alt) + '.' if alt
                           else 'No team has a free place now; ask your teacher.'))
    m.team = team
    for inv in pending(db, to_user_id=user.id):
        inv.status, inv.answered_at = 'cancelled', now()
    return team, True


def matrix(db, user_id=None, r=None):
    """Rows for the seat matrix: [{name, n, places: [state...], locked, mine, members (names, only where allowed)}].
    States: you | taken | free | locked. Occupied places are anonymous unless the course shows names (or it is your team)."""
    r = r or rules(db)
    mine = team_of(db, user_id) if user_id else None
    waiting = dict(db.execute(select(TeamInvite.team, func.count()).where(TeamInvite.course_id == cid(), TeamInvite.status == 'pending',
                                                                        TeamInvite.kind == 'invite').group_by(TeamInvite.team)).all())
    out = []
    for n_ in names(db):
        ms = members(db, n_)
        locked = team_locked(db, n_, r)
        places = []
        for i in range(max(r['max_size'], len(ms))):
            if i < len(ms):
                places.append('you' if ms[i].id == user_id else 'taken')
            else:
                places.append('locked' if locked else 'free')
        show = r.get('show_names') or n_ == mine
        out.append({'name': n_, 'n': len(ms), 'places': places, 'locked': locked, 'mine': n_ == mine,
                    'free': 0 if locked else max(0, r['max_size'] - len(ms)), 'full': len(ms) >= r['max_size'],
                    'members': [x.full_name for x in ms] if show else [], 'pending': waiting.get(n_, 0)})
    return out


def propose_split(n, mn, mx, smaller=0):
    """The fewest teams of mn..mx for n students, using teams of mn-1 only when n does not divide (at most `smaller`
    of them; decision d: a team of 3 only when the numbers do not divide evenly). Returns {size: count} or None."""
    best = None
    for k_small in range(0, smaller + 1):
        rest = n - k_small * (mn - 1)
        if rest < 0:
            break
        import math
        for k in range(math.ceil(rest / mx) if rest else 0, (rest // mn if mn else 0) + 1):
            if k * mn <= rest <= k * mx:
                sizes, left = {}, rest
                for i in range(k):                    # spread evenly: some teams of mx, the rest smaller
                    s_ = math.ceil(left / (k - i))
                    sizes[s_] = sizes.get(s_, 0) + 1
                    left -= s_
                if k_small:
                    sizes[mn - 1] = sizes.get(mn - 1, 0) + k_small
                best = sizes
                break
        if best:
            return best
    return None


def split_text(sizes):
    return ', '.join(f'{c} team{"s" if c > 1 else ""} of {s}' for s, c in sorted(sizes.items(), reverse=True))


def feasibility(n_students, mn, mx, smaller_if_uneven=False):
    """Can n students be split into teams of mn..mx? Returns (ok, text, (k_min, k_max) team counts)."""
    if n_students <= 0:
        return True, 'No students yet.', (0, 0)
    import math
    k_lo, k_hi = math.ceil(n_students / mx), n_students // mn
    if k_lo <= k_hi:
        plan = propose_split(n_students, mn, mx)
        return True, f'{n_students} students fit in {k_lo} to {k_hi} teams of {mn}–{mx}' + (f' (for example {split_text(plan)})' if plan else '') + '.', (k_lo, k_hi)
    if smaller_if_uneven and mn > 1:
        plan = propose_split(n_students, mn, mx, smaller=mx)
        if plan:
            return True, (f'{n_students} students do not divide into teams of {mn}–{mx}. Proposed: {split_text(plan)} '
                          f'(teams of {mn - 1} only because the numbers do not divide).'), (k_lo, k_hi)
    return False, (f'{n_students} students cannot all be placed in teams of {mn}–{mx}: {k_lo} teams leave someone short. '
                   'Options: allow one team one size smaller or larger, or place the remaining students by hand.'), (k_lo, k_hi)


def generate(db, user, count, prefix='Team'):
    """Create empty teams 'Team 01'..: only names that do not exist yet. Returns the names created."""
    lock_course(db)
    have = {x.lower() for x in names(db)}
    made = []
    width = max(2, len(str(count)))
    i = 1
    while len(made) + len(have) < count + len(have) and len(made) < count and i < 1000:
        name = f'{prefix} {i:0{width}d}'
        if name.lower() not in have:
            _add_name(db, name, user)
            made.append(name)
            have.add(name.lower())
        i += 1
    return made


def place_unassigned(db, user):
    """Teacher action (hybrid mode): put every student without a team into the teams with the most free places, never over the
    maximum and never into a locked team. Returns (placed, left_over)."""
    lock_course(db)
    r = rules(db)
    loose = classmates_without_team(db)
    placed = 0
    for s in loose:
        sz = sizes(db)
        options = [(r['max_size'] - sz.get(n, 0), n) for n in names(db) if not team_locked(db, n, r) and sz.get(n, 0) < r['max_size']]
        if not options:
            break
        options.sort(key=lambda x: (-x[0], x[1].lower()))
        _set_team(db, s.id, options[0][1])
        db.flush()
        placed += 1
    return placed, len(loose) - placed


def set_team_lock(db, user, name, locked):
    r = rules(db)
    lt = set(r.get('locked_teams') or [])
    (lt.add if locked else lt.discard)(name)
    r['locked_teams'] = sorted(lt)
    settings.put(db, 'team_rules', r, user)


def overview_counts(db):
    r = rules(db)
    sz = sizes(db)
    enrolled = len(classmates_without_team(db)) + sum(sz.values())
    complete = sum(1 for n in names(db) if is_complete(sz.get(n, 0), r))
    incomplete = sum(1 for n in names(db) if 0 < sz.get(n, 0) < r['min_size'])
    empty = sum(1 for n in names(db) if sz.get(n, 0) == 0)
    return {'enrolled': enrolled, 'assigned': sum(sz.values()), 'unassigned': len(classmates_without_team(db)),
            'complete': complete, 'incomplete': incomplete, 'empty': empty, 'teams': len(names(db))}


def is_complete(n, r):
    """THE definition used on the Teams page, in analytics and on the attention list: min_size <= members <= max_size."""
    return r['min_size'] <= n <= r['max_size']
