"""The rules of the course: who may open which quiz, attempt limits, grading, tasks and progress.
Every rule is checked here on the server; pages only display the outcome."""
import hashlib
import os
import re
import secrets
import uuid
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from . import config, policy, quizfmt
from .models import Answer, Attempt, AttemptGrant, Quiz, Submission, SubmissionFile, Task, User, now

# ---------------- quizzes ----------------


def quiz_state(quiz: Quiz, t=None):
    """open | locked | not_open | closed | removed"""
    t = t or now()
    if not quiz.present:
        return 'removed'
    if quiz.locked:
        return 'locked'
    if quiz.opens_at and t < quiz.opens_at:
        return 'not_open'
    if quiz.closes_at and t > quiz.closes_at:
        return 'closed'
    return 'open'


STATE_TEXT = {'open': 'Open', 'locked': 'Locked', 'not_open': 'Not open yet', 'closed': 'Closed', 'removed': 'Removed'}


def attempts_allowed(db: Session, quiz: Quiz, user: User):
    extra = db.scalar(select(AttemptGrant.extra).where(AttemptGrant.quiz_id == quiz.id, AttemptGrant.user_id == user.id)) or 0
    return quiz.max_attempts + extra


def attempts_of(db: Session, quiz: Quiz, user: User, include_void=False):
    q = select(Attempt).where(Attempt.quiz_id == quiz.id, Attempt.user_id == user.id)
    if not include_void:
        q = q.where(Attempt.status != 'voided')
    return list(db.scalars(q.order_by(Attempt.number)))


def released(quiz: Quiz, t=None):
    """A graded quiz's results are out: released now, or its scheduled release time has passed."""
    return bool(quiz.results_released or (quiz.release_at and (t or now()) >= quiz.release_at))


def results_visible(quiz: Quiz, t=None):
    """Students may see their score. Practice: always. Graded: only when the teacher chose 'immediate' or released it."""
    return quiz.kind == 'practice' or quiz.show_results == 'immediate' or released(quiz, t)


def answers_visible(quiz: Quiz, t=None):
    """Students may see correct answers, explanations and per-question marks and feedback."""
    return quiz.kind == 'practice' or quiz.show_results == 'immediate' or (released(quiz, t) and quiz.release_level == 'full')


def _lock_user(db: Session, user: User):
    """Serialise attempt creation for one student (two tabs cannot both start an attempt)."""
    db.execute(select(User.id).where(User.id == user.id).with_for_update())


def start_attempt(db: Session, quiz: Quiz, user: User):
    """Start (or resume) a graded attempt. Starting counts against the limit."""
    if quiz_state(quiz) != 'open':
        raise HTTPException(403, 'This quiz is not open.')
    _lock_user(db, user)
    current = attempts_of(db, quiz, user)
    for a in current:
        if a.status == 'in_progress':
            return a
    if len(current) >= attempts_allowed(db, quiz, user):
        raise HTTPException(403, 'You have used all your attempts for this quiz.')
    number = (db.scalar(select(func.max(Attempt.number)).where(Attempt.quiz_id == quiz.id, Attempt.user_id == user.id)) or 0) + 1
    a = Attempt(quiz_id=quiz.id, user_id=user.id, number=number, snapshot=quiz.content, seed=secrets.randbelow(10 ** 6))
    db.add(a)
    db.flush()
    return a


def can_submit(attempt: Attempt, quiz: Quiz, t=None):
    t = t or now()
    if attempt.status != 'in_progress':
        return False, 'This attempt was already submitted or was voided.'
    state = quiz_state(quiz, t)
    grace = timedelta(minutes=config.SUBMIT_GRACE_MIN)
    if state == 'closed' and quiz.closes_at and t <= quiz.closes_at + grace:
        state = 'open'
    if state != 'open':
        return False, 'This quiz is no longer open, so the attempt cannot be submitted.'
    return True, ''


def deadline_of(attempt: Attempt):
    limit = (attempt.snapshot or {}).get('time_limit_minutes')
    return attempt.started_at + timedelta(minutes=limit) if limit else None


def record_answers(db: Session, attempt: Attempt, form):
    content = attempt.snapshot
    responses = {q['id']: quizfmt.response_from_form(q, form) for q in content['questions']}
    result = quizfmt.grade(content, responses)
    attempt.answers.clear()
    db.flush()
    for i, q in enumerate(content['questions']):
        r = result['results'][q['id']]
        attempt.answers.append(Answer(question_id=q['id'], position=i, response=responses[q['id']], status=r['status'],
                                      auto_points=r['points'], max_points=r['max']))
    t = now()
    attempt.status = 'submitted'
    attempt.submitted_at = t
    dl = deadline_of(attempt)
    attempt.over_time = bool(dl and t > dl + timedelta(minutes=config.SUBMIT_GRACE_MIN))
    attempt.auto_points = result['points']
    attempt.max_score = result['max']
    recompute(attempt)
    return attempt


def recompute(attempt: Attempt):
    attempt.score = round(sum(a.points for a in attempt.answers), 2)
    attempt.needs_grading = any(a.status == 'manual' and a.manual_points is None for a in attempt.answers)


def submit_practice(db: Session, quiz: Quiz, user: User, form):
    if quiz.kind != 'practice':
        raise HTTPException(400, 'Not a practice set.')
    if quiz_state(quiz) != 'open':
        raise HTTPException(403, 'This practice set is not open.')
    _lock_user(db, user)
    used = attempts_of(db, quiz, user)
    if len(used) >= attempts_allowed(db, quiz, user):
        raise HTTPException(403, 'You have used all your practice attempts for this set.')
    a = Attempt(quiz_id=quiz.id, user_id=user.id, number=len(used) + 1, snapshot=quiz.content)
    db.add(a)
    db.flush()
    return record_answers(db, a, form)


def best_attempt(attempts):
    done = [a for a in attempts if a.status == 'submitted']
    return max(done, key=lambda a: (a.score / a.max_score if a.max_score else 0, -a.number)) if done else None


# ---------------- tasks and submissions ----------------

def cid():
    from . import ctx
    return ctx.course_id()


def tasks_for(db: Session, user: User):
    q = select(Task).where(Task.course_id == cid(), Task.active.is_(True), or_(
        Task.target == 'all',
        (Task.target == 'team') & (Task.target_team == user.team) & (Task.target_team.is_not(None)),
        (Task.target == 'student') & (Task.target_user_id == user.id)))
    return list(db.scalars(q.order_by(Task.due_at.is_(None), Task.due_at, Task.id)))


def task_visible(task: Task, user: User):
    return task.active and task.course_id == cid() and (task.target == 'all' or (task.target == 'team' and task.target_team and task.target_team == user.team)
                            or (task.target == 'student' and task.target_user_id == user.id))


def students_for_task(db: Session, task: Task, include_preview=False):
    q = select(User).where(User.class_member() if not include_preview else User.with_role('student'), User.active.is_(True))
    if task.target == 'team':
        q = q.where(User.in_team(task.target_team))
    elif task.target == 'student':
        q = q.where(User.id == task.target_user_id)
    return list(db.scalars(q.order_by(User.student_id, User.username)))


def submission_blocked(task: Task, sub: Submission | None, t=None):
    t = t or now()
    if sub and sub.graded_at:
        return 'This work has been graded, so it cannot be changed.'
    if task.due_at and t > task.due_at and task.late_policy == 'block':
        return 'The deadline has passed and this task does not accept late work.'
    return None


def effective_grade(sub: Submission):
    if sub.grade is None:
        return None
    if sub.is_late and sub.task.late_policy == 'penalty' and sub.task.late_penalty:
        return round(sub.grade * (100 - sub.task.late_penalty) / 100, 2)
    return sub.grade


SAFE_NAME = re.compile(r'[^A-Za-z0-9._ -]+')


def clean_filename(name):
    name = os.path.basename((name or '').replace('\\', '/')).strip()
    name = SAFE_NAME.sub('_', name)[:200].strip(' .')
    return name or 'file'


def check_upload(name, size):
    ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
    from . import policy
    if ext not in policy.allowed_ext():
        return f'{name}: this file type is not allowed. Allowed: {", ".join(policy.allowed_ext())}.'
    if size > policy.max_file_bytes():
        return f'{name}: the file is larger than {policy.max_file_bytes() // (1024 * 1024)} MB.'
    if size == 0:
        return f'{name}: the file is empty.'
    return None


async def read_uploads(files):
    """Read uploaded files with size and type checks. Returns ([(name, bytes)], [errors])."""
    out, errors = [], []
    files = [f for f in files if getattr(f, 'filename', None)]
    from . import policy
    if len(files) > policy.max_files():
        return [], [f'You can attach at most {policy.max_files()} files.']
    for f in files:
        name = clean_filename(f.filename)
        data = await f.read(policy.max_file_bytes() + 1)
        err = check_upload(name, len(data))
        if err:
            errors.append(err)
        else:
            out.append((name, data))
    return out, errors


def store_file(sub: Submission, name, data):
    folder = os.path.join(config.UPLOAD_DIR, str(sub.task_id), str(sub.user_id))
    os.makedirs(folder, exist_ok=True)
    ext = name.rsplit('.', 1)[-1].lower()
    stored = f'{sub.task_id}/{sub.user_id}/{uuid.uuid4().hex}.{ext}'
    with open(os.path.join(config.UPLOAD_DIR, stored), 'wb') as fh:
        fh.write(data)
    sub.files.append(SubmissionFile(original_name=name, stored_name=stored, size=len(data), sha256=hashlib.sha256(data).hexdigest()))


def file_path(f: SubmissionFile):
    path = os.path.abspath(os.path.join(config.UPLOAD_DIR, f.stored_name))
    if not path.startswith(os.path.abspath(config.UPLOAD_DIR) + os.sep):
        raise HTTPException(404)
    return path


def remove_files(sub: Submission):
    for f in list(sub.files):
        try:
            os.remove(file_path(f))
        except OSError:
            pass
        sub.files.remove(f)


def storage_used(db: Session):
    return db.scalar(select(func.coalesce(func.sum(SubmissionFile.size), 0)))


def human_size(n):
    n = float(n or 0)
    for unit in ('bytes', 'KB', 'MB', 'GB'):
        if n < 1024 or unit == 'GB':
            return f'{n:,.0f} {unit}' if unit == 'bytes' else f'{n:,.1f} {unit}'
        n /= 1024


# ---------------- progress across the semester ----------------

def progress(db: Session, students, for_student=False):
    """{student id: {week: {...}}} for the class overview and the student dashboard."""
    ids = [s.id for s in students]
    if not ids:
        return {}
    quizzes = {q.id: q for q in db.scalars(select(Quiz).where(Quiz.course_id == cid(), Quiz.present.is_(True)))}
    attempts = [a for a in db.scalars(select(Attempt).where(Attempt.user_id.in_(ids), Attempt.status == 'submitted',
                                                            Attempt.quiz_id.in_(list(quizzes) or [-1])))]
    tasks = list(db.scalars(select(Task).where(Task.course_id == cid(), Task.active.is_(True))))
    subs = list(db.scalars(select(Submission).where(Submission.user_id.in_(ids), Submission.task_id.in_([t.id for t in tasks] or [-1]))))
    out = {s.id: {w: {'graded': None, 'graded_pending': False, 'practice_best': None, 'practice_n': 0,
                      'tasks': 0, 'submitted': 0, 'graded_hidden': False} for w in policy.units()} for s in students}
    for a in attempts:
        qz = quizzes.get(a.quiz_id)
        if not qz or not 1 <= qz.week <= policy.n_units():
            continue
        cell = out[a.user_id][qz.week]
        pct = a.percent
        if qz.kind == 'graded' and for_student and not results_visible(qz):
            cell['graded_hidden'] = True
        elif qz.kind == 'graded':
            if cell['graded'] is None or pct > cell['graded']:
                cell['graded'] = pct
            cell['graded_pending'] |= a.needs_grading
        else:
            cell['practice_n'] += 1
            if cell['practice_best'] is None or pct > cell['practice_best']:
                cell['practice_best'] = pct
    by_student = {s.id: s for s in students}
    for t in tasks:
        if not t.week or not 1 <= t.week <= policy.n_units():
            continue
        for sid, s in by_student.items():
            if task_visible(t, s):
                out[sid][t.week]['tasks'] += 1
    task_week = {t.id: t.week for t in tasks}
    for sub in subs:
        w = task_week.get(sub.task_id)
        if w and 1 <= w <= policy.n_units():
            out[sub.user_id][w]['submitted'] += 1
    return out


def quiz_stats(db: Session, quiz: Quiz):
    attempts = list(db.scalars(select(Attempt).join(User, User.id == Attempt.user_id)
                               .where(Attempt.quiz_id == quiz.id, Attempt.status == 'submitted', User.is_preview.is_(False))))
    pcts = sorted(a.percent for a in attempts)
    per_q = {}
    for a in attempts:
        for ans in a.answers:
            d = per_q.setdefault(ans.question_id, [0.0, 0.0])
            d[0] += ans.points
            d[1] += ans.max_points
    return {
        'n': len(attempts), 'students': len({a.user_id for a in attempts}),
        'mean': round(sum(pcts) / len(pcts)) if pcts else None,
        'median': pcts[len(pcts) // 2] if pcts else None,
        'pending': sum(1 for a in attempts if a.needs_grading),
        'per_question': {k: round(100 * v[0] / v[1]) if v[1] else 0 for k, v in per_q.items()},
    }


# ---------------- students who may need help ----------------

AT_RISK_RULES = ('a graded quiz below 50%', 'two or more home tasks missing after their deadline', 'no login for 7 days')


def at_risk(db: Session, students, t=None):
    """[{'user', 'name', 'reasons'}] for active class students; simple, explainable rules (AT_RISK_RULES)."""
    t = t or now()
    out = []
    if not students:
        return out
    ids = [s.id for s in students]
    tasks = [x for x in db.scalars(select(Task).where(Task.course_id == cid(), Task.active.is_(True), Task.due_at.is_not(None), Task.due_at < t))]
    subs = {(x.task_id, x.user_id) for x in db.scalars(select(Submission).where(Submission.user_id.in_(ids)))}
    low = {}
    for a in db.scalars(select(Attempt).join(Quiz, Quiz.id == Attempt.quiz_id).where(
            Attempt.user_id.in_(ids), Attempt.status == 'submitted', Quiz.kind == 'graded', Quiz.course_id == cid(),
            Attempt.needs_grading.is_(False))):
        if a.percent < 50:
            low.setdefault(a.user_id, []).append(f'{a.quiz.title.split(":")[0]} {a.percent}%')
    for s in students:
        if not s.active:
            continue
        reasons = []
        if s.id in low:
            reasons.append('low graded quiz: ' + ', '.join(low[s.id]))
        missing = [x.title for x in tasks if task_visible(x, s) and (x.id, s.id) not in subs]
        if len(missing) >= 2:
            reasons.append(f'{len(missing)} home tasks missing after the deadline')
        if not s.last_login_at or s.last_login_at < t - timedelta(days=7):
            reasons.append('no login for 7 days' if s.last_login_at else 'has never logged in')
        if reasons:
            out.append({'user': s, 'name': f'{s.full_name} ({s.student_id or s.username})', 'reasons': reasons})
    return out
