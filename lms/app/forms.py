"""Reflections and fillable templates (2.2): one engine for both.

A FormTemplate is set up once by a teacher (or built from one of the course's own template files) and opens in every week
listed in `weeks` (or once). Students write in the LMS with autosave; a team template has one shared response per team with a
version check, so two teammates never silently overwrite each other. Every submitted version is kept. Teachers review,
give feedback and release it; nothing becomes a mark unless the template is graded.
"""
import os
import re
from datetime import date, datetime, time, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import config, policy, settings, teams
from .ctx import course_id as cid
from .models import CourseMember, FormResponse, FormTemplate, FormVersion, User, now

TYPES = ('long', 'short')


class FormError(Exception):
    pass


# ---------------- building templates ----------------

def slug(text, taken):
    base = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')[:30] or 'q'
    s, i = base, 2
    while s in taken:
        s, i = f'{base}-{i}', i + 1
    taken.add(s)
    return s


def questions_from_lines(text):
    """Teacher's question box: one question per line, optional help after ' | '. A line ending in '(short)' is a one-line answer."""
    out, taken = [], set()
    for line in (text or '').splitlines():
        line = line.strip()
        if not line:
            continue
        label, _, help_ = line.partition('|')
        label = label.strip()
        typ = 'long'
        if label.lower().endswith('(short)'):
            label, typ = label[:-7].strip(), 'short'
        out.append({'id': slug(label, taken), 'label': label[:300], 'type': typ, 'help': help_.strip()[:500], 'required': True})
    return out[:30]


def questions_to_lines(qs):
    return '\n'.join(q['label'] + (' (short)' if q.get('type') == 'short' else '') + (f' | {q["help"]}' if q.get('help') else '') for q in qs or [])


def from_markdown(md):
    """A course template file -> (intro, questions). Generic: numbered bold items and '## ' sections become long answers,
    '**Label:**' lines and '- **Label:** (e.g. ...)' bullets become short answers with the example as help. Tables and
    instructions about copying files into a repository are left out."""
    intro, qs, taken = [], [], set()
    section, buf = None, []

    def flush():
        nonlocal section, buf
        if section and section.lower() == 'signatures':
            qs.append({'id': 'signatures', 'label': 'Signatures', 'type': 'signatures', 'required': False,
                       'help': 'Each member confirms they agree to this document (replaces signing in the repository).'})
        elif section:
            help_ = ' '.join(x for x in buf if not x.startswith('|')).strip()
            qs.append({'id': slug(section, taken), 'label': section, 'type': 'long', 'help': help_[:500], 'required': True})
        section, buf = None, []
    for raw in md.splitlines():
        line = raw.strip()
        if line.startswith('# '):
            continue
        if line.startswith('> '):
            txt = line[2:]
            txt = re.sub(r'\s*(Add it to|Copy this file|Save it)[^.]*(repository|repo)[^.]*\.', '', txt)
            txt = re.sub(r'\s*[^.]*\b(in|inside) the LMS\b[^.]*\.', '', txt).strip()   # it is already in the LMS
            if txt:
                intro.append(txt)
            continue
        m = re.match(r'^\d+\.\s+\*\*(.+?)\*\*\s*(.*)$', line)
        if m:
            flush()
            qs.append({'id': slug(m.group(1), taken), 'label': m.group(1).strip(), 'type': 'long',
                       'help': m.group(2).strip(' ()'), 'required': True})
            continue
        m = re.match(r'^(?:-\s+)?\*\*(.+?):\*\*\s*(.*)$', line)
        if m:
            if section:
                buf.append('')
            label, help_ = m.group(1).strip(), m.group(2).strip()
            if section:            # a labelled bullet inside a section: its own short answer
                qs.append({'id': slug(label, taken), 'label': label, 'type': 'short', 'help': help_.strip(' ()'), 'required': False})
            else:
                qs.append({'id': slug(label, taken), 'label': label, 'type': 'short', 'help': help_.strip(' ()'), 'required': label.lower() != 'mentor(s)'})
            continue
        if line.startswith('## '):
            flush()
            section = line[3:].strip()
            continue
        if section is not None and line:
            buf.append(re.sub(r'[*_`]', '', line))
    flush()
    # a section made only of labelled bullets needs no extra long answer
    labels = [q for q in qs]
    out = []
    for i, q in enumerate(labels):
        if q['type'] == 'long' and not q['help'] and i + 1 < len(labels) and labels[i + 1]['type'] == 'short':
            continue
        out.append(q)
    return ' '.join(intro), out


def repo_templates():
    """The course's own template files in the image (templates/*.md)."""
    d = os.path.join(config.CONTENT_DIR, 'templates')
    try:
        return sorted(f for f in os.listdir(d) if f.endswith('.md'))
    except OSError:
        return []


def import_repo_template(db, user, name, kind='document', owner='team', weeks=None):
    if name not in repo_templates():
        raise FormError('No such course template.')
    path = os.path.join(config.CONTENT_DIR, 'templates', name)
    md = open(path, encoding='utf-8').read()
    title = next((l[2:].strip() for l in md.splitlines() if l.startswith('# ')), name)
    intro, qs = from_markdown(md)
    if not qs:
        raise FormError('That file has no questions or sections the LMS can turn into a form.')
    t = FormTemplate(course_id=cid(), kind=kind, title=title, intro=intro, owner=owner, questions=qs, weeks=weeks or None,
                     source=f'repo:templates/{name}', created_by=user.id if user else None)
    db.add(t)
    db.flush()
    return t


def ensure_course_defaults(db, log=print):
    """Repo-synced course: create, once, the weekly reflection, the team charter and the problem ranking from the course's own
    files (templates/weekly-reflection.md, team-charter.md, problem-ranking.md). Never overwrites a teacher's later edits."""
    have = {t.source for t in db.scalars(select(FormTemplate).where(FormTemplate.course_id == cid()))}
    made = []
    n = policy.n_units()
    if 'weekly-reflection.md' in repo_templates() and 'repo:templates/weekly-reflection.md' not in have:
        t = import_repo_template(db, None, 'weekly-reflection.md', kind='reflection', owner='individual', weeks=list(range(1, n + 1)))
        t.title = 'Weekly reflection'
        made.append(t.title)
    if 'team-charter.md' in repo_templates() and 'repo:templates/team-charter.md' not in have:
        t = import_repo_template(db, None, 'team-charter.md', kind='document', owner='team', weeks=None)
        t.visibility = 'team'
        made.append(t.title)
    if 'problem-ranking.md' in repo_templates() and 'repo:templates/problem-ranking.md' not in have:   # 2.4 (decision c)
        t = import_repo_template(db, None, 'problem-ranking.md', kind='document', owner='team', weeks=None)
        t.visibility = 'team'
        made.append(t.title)
    for m in made:
        log(f'created "{m}" from the course template')
    return made


# ---------------- availability ----------------

def week_start(w):
    sem = policy.get('semester')
    s = sem.get('start')
    if not s:
        return None
    return date.fromisoformat(s) + timedelta(days=7 * (w - 1))


def due_of(t: FormTemplate, week):
    rule = policy.get('reflection_due') if (t.weeks and t.due_days is None and t.kind == 'reflection') else None
    if rule:                                   # 2.4 (decision f): e.g. the Friday of each week at 23:59, course time
        from .teams import week_day_time
        return week_day_time({**rule, 'week': week}) or t.due_at
    if t.weeks and t.due_days is not None:
        ws = week_start(week)
        if ws:
            from .web import tz
            return datetime.combine(ws + timedelta(days=t.due_days), time(23, 59), tzinfo=tz())
        return None
    return t.due_at


def open_weeks(t: FormTemplate):
    """Weeks in which this template is open to students now (released weeks only); [0] for a one-off template."""
    if not t.weeks:
        return [0]
    cur = current_week()
    return [w for w in t.weeks if 1 <= w <= policy.n_units() and policy.week_open(w) and (cur is None or w <= cur)]


def current_week(today=None):
    """The teaching week now, from the term's start date (None when the term has no start date: then the teacher's week
    release settings alone decide what is open)."""
    s = (policy.get('semester') or {}).get('start')
    if not s:
        return None
    from .web import now_local
    d = (today or now_local().date()) - date.fromisoformat(s)
    return max(1, d.days // 7 + 1) if d.days >= 0 else 0


def templates_for(db, kind=None, include_inactive=False):
    q = select(FormTemplate).where(FormTemplate.course_id == cid())
    if not include_inactive:
        q = q.where(FormTemplate.active.is_(True))
    if kind:
        q = q.where(FormTemplate.kind == kind)
    out = list(db.scalars(q.order_by(FormTemplate.kind.desc(), FormTemplate.id)))
    return [t for t in out if (t.kind == 'reflection' and policy.feature('reflections')) or (t.kind == 'document' and policy.feature('templates'))]


def owner_key(t: FormTemplate, user, team):
    if t.owner == 'team':
        if not team:
            raise FormError('This is a team document: join a team first.')
        return f't:{team}'
    return f'u:{user.id}'


def response(db, t, week, user, team=None, create=False, lock=False):
    team = team if team is not None else teams.team_of(db, user.id)
    key = owner_key(t, user, team)
    q = select(FormResponse).where(FormResponse.template_id == t.id, FormResponse.week == week, FormResponse.owner_key == key)
    if lock:
        q = q.with_for_update()
    r = db.scalar(q)
    if r is None and create:
        from sqlalchemy.exc import IntegrityError
        try:
            with db.begin_nested():
                r = FormResponse(template_id=t.id, course_id=t.course_id, week=week, owner_key=key, team=team if t.owner == 'team' else None,
                                 user_id=user.id if t.owner == 'individual' else None, answers={}, status='draft', version=0)
                db.add(r)
                db.flush()
        except IntegrityError:                    # a teammate created it at the same moment: use theirs
            r = db.scalar(q)
    return r


def clean_answers(t, form_get):
    out = {}
    for q in t.questions:
        if q.get('type') == 'signatures':
            continue
        v = (form_get(f'q_{q["id"]}') or '').strip()
        out[q['id']] = v[:20000] if q.get('type') != 'short' else v[:500]
    return out


def words(text):
    return len(re.findall(r'\w+', text or ''))


def save(db, t, week, user, answers, version=None, submit=False):
    """Save a draft (autosave or button) or submit. Team documents: refuses when `version` is older than the stored one."""
    if not t.active:
        raise FormError('This activity is closed.')
    if week not in open_weeks(t):
        raise FormError('This activity is not open for that week.')
    r = response(db, t, week, user, create=True, lock=True)
    if r.feedback_released and r.status == 'submitted':
        raise FormError('Your teacher has already given feedback on this, so it cannot be changed.')
    if t.owner == 'team' and version is not None and int(version) < r.version:
        raise FormError('stale')
    if r.status == 'submitted' and not submit:
        raise FormError('Already submitted: your submission stays as it is. To change it, edit and press Submit again.')
    if submit:
        missing = [q['label'] for q in t.questions if q.get('required') and not (answers.get(q['id']) or '').strip()]
        if missing:
            r.answers, r.saved_at, r.saved_by = answers, now(), user.id
            r.version += 1
            raise FormError('Answer these before submitting: ' + '; '.join(missing[:5]) + ('…' if len(missing) > 5 else ''))
    old_text = {k: v for k, v in (r.answers or {}).items() if k != 'signatures'}
    if (r.answers or {}).get('signatures') and old_text == answers:
        answers = dict(answers, signatures=r.answers['signatures'])   # unchanged text: signatures stay
    # changed text: earlier signatures no longer cover it, so everyone signs again
    r.answers, r.saved_at, r.saved_by = answers, now(), user.id
    r.version += 1
    if submit:
        r.status, r.submitted_at, r.submitted_by = 'submitted', now(), user.id
        db.add(FormVersion(response_id=r.id, answers=answers, submitted_by=user.id))
    return r


# ---------------- what a student sees ----------------

def student_items(db, user, team=None):
    """Every open reflection / document for this student, newest week first: [{t, week, r, due, status, url}]."""
    team = team if team is not None else teams.team_of(db, user.id)
    out = []
    for t in templates_for(db):
        if t.owner == 'team' and not team:
            continue
        for w in sorted(open_weeks(t), reverse=True):
            try:
                r = response(db, t, w, user, team)
            except FormError:
                r = None
            out.append({'t': t, 'week': w, 'r': r, 'due': due_of(t, w), 'status': r.status if r else 'none',
                        'url': f'/forms/{t.id}' + (f'?week={w}' if w else '')})
    return out


def status_text(item):
    r = item['r']
    if not r or (r.status == 'draft' and not any((v or '').strip() for v in (r.answers or {}).values())):
        return 'Not started'
    if r.status == 'draft':
        return 'Draft saved'
    return 'Submitted' + (' · feedback' if r.feedback_released and r.feedback else '')


def team_documents(db, user, team):
    out = []
    for i in student_items(db, user, team):
        if i['t'].owner == 'team':
            i['status_text'] = status_text(i)
            i['title'] = i['t'].title
            out.append(i)
    return out


# ---------------- what teachers see ----------------

def eligible(db, t):
    """Who must answer: class students (individual) or teams with at least one member (team)."""
    from sqlalchemy import or_  # noqa
    studs = list(db.scalars(select(User).where(User.class_member(), User.active.is_(True)).order_by(User.full_name)))
    if t.owner == 'team':
        return [(f't:{n}', n, None) for n in teams.names(db) if teams.members(db, n)]
    return [(f'u:{s.id}', s.full_name, s) for s in studs]


def completion(db, t, week):
    rows = {r.owner_key: r for r in db.scalars(select(FormResponse).where(FormResponse.template_id == t.id, FormResponse.week == week))}
    out = []
    for key, label, s in eligible(db, t):
        r = rows.get(key)
        st = 'submitted' if r and r.status == 'submitted' else ('draft' if r and any((v or '').strip() for v in (r.answers or {}).values()) else 'none')
        out.append({'key': key, 'label': label, 'user': s, 'r': r, 'status': st,
                    'late': bool(r and r.submitted_at and due_of(t, week) and r.submitted_at > due_of(t, week))})
    n = len(out)
    sub = sum(1 for x in out if x['status'] == 'submitted')
    return out, {'eligible': n, 'submitted': sub, 'draft': sum(1 for x in out if x['status'] == 'draft'),
                 'none': sum(1 for x in out if x['status'] == 'none'), 'rate': round(100 * sub / n, 1) if n else None,
                 'awaiting_feedback': sum(1 for x in out if x['status'] == 'submitted' and not (x['r'].feedback_released))}


def awaiting_feedback(db):
    """Submitted reflections and documents in this course without released feedback (teacher attention list)."""
    return db.scalar(select(func.count()).select_from(FormResponse).join(FormTemplate, FormTemplate.id == FormResponse.template_id).where(
        FormResponse.course_id == cid(), FormResponse.status == 'submitted', FormResponse.feedback_released.is_(False),
        FormTemplate.active.is_(True))) or 0


def parse_weeks(text):
    text = (text or '').strip()
    if not text:
        return None
    out = set()
    for part in re.split(r'[,\s]+', text):
        if not part:
            continue
        m = re.fullmatch(r'(\d+)(?:-(\d+))?', part)
        if not m:
            raise FormError('Weeks look like "1-14" or "1, 3, 5".')
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if not (1 <= a <= b <= 52):
            raise FormError('Weeks must be between 1 and 52.')
        out.update(range(a, b + 1))
    return sorted(out)


def weeks_text(ws):
    if not ws:
        return ''
    ws = sorted(ws)
    runs, start, prev = [], ws[0], ws[0]
    for w in ws[1:] + [None]:
        if w is not None and w == prev + 1:
            prev = w
            continue
        runs.append(f'{start}-{prev}' if prev != start else f'{start}')
        if w is not None:
            start = prev = w
    return ', '.join(runs)


def sign(db, t, week, user, agree=True):
    """A team member confirms (signs) a team document. Kept in answers['signatures'] = {user id: ISO time}; not a text edit,
    so it never conflicts with a teammate's writing and it is allowed after submission."""
    if not any(q.get('type') == 'signatures' for q in t.questions):
        raise FormError('This document has no signatures.')
    r = response(db, t, week, user, create=True, lock=True)
    a = dict(r.answers or {})
    if agree:
        missing = [q['label'] for q in t.questions if q.get('required') and q.get('type') != 'signatures' and not (a.get(q['id']) or '').strip()]
        if missing:
            raise FormError('Fill in the document before signing: ' + '; '.join(missing[:4]) + ('…' if len(missing) > 4 else ''))
    sigs = dict(a.get('signatures') or {})
    if agree:
        sigs[str(user.id)] = now().isoformat()
    else:
        sigs.pop(str(user.id), None)
    a['signatures'] = sigs
    r.answers = a
    if r.status == 'submitted':
        db.add(FormVersion(response_id=r.id, answers=a, submitted_by=user.id))
    return r
