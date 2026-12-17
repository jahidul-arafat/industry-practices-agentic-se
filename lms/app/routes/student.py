"""Student portal: dashboard, weeks, graded quizzes, practice sets, tasks, feedback."""
import secrets

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import config, logic, quizfmt
from ..db import get_db
from ..models import Attempt, Feedback, Quiz, Submission, now
from ..security import audit, csrf_protect, flash, require_student
from ..web import render

router = APIRouter(prefix='/student', dependencies=[Depends(csrf_protect)])


def week_quizzes(db, week=None):
    q = select(Quiz).where(Quiz.present.is_(True))
    if week:
        q = q.where(Quiz.week == week)
    return list(db.scalars(q.order_by(Quiz.week, Quiz.kind, Quiz.set_no)))


@router.get('')
def dashboard(request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    prog = logic.progress(db, [user], for_student=True)[user.id]
    quizzes = week_quizzes(db)
    open_quizzes = [q for q in quizzes if logic.quiz_state(q) == 'open']
    weeks_with_content = sorted({q.week for q in quizzes} | {w for w, c in prog.items() if c['tasks']})
    t = now()
    tasks = logic.tasks_for(db, user)
    subs = {s.task_id: s for s in db.scalars(select(Submission).where(Submission.user_id == user.id))}
    upcoming = [x for x in tasks if x.due_at and x.due_at > t and x.id not in subs][:8]
    closing = [q for q in open_quizzes if q.closes_at]
    feedback = list(db.scalars(select(Feedback).where(Feedback.student_id == user.id).order_by(Feedback.created_at.desc()).limit(5)))
    graded_subs = [s for s in subs.values() if s.graded_at]
    return render(request, 'student/dashboard.html', user=user, prog=prog, weeks=weeks_with_content, open_quizzes=open_quizzes,
                  upcoming=upcoming, closing=closing, feedback=feedback, unread=sum(1 for f in feedback if not f.read_at),
                  graded_subs=sorted(graded_subs, key=lambda s: s.graded_at, reverse=True)[:5], effective_grade=logic.effective_grade)


@router.get('/week/{week}')
def week_page(week: int, request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    if not 1 <= week <= 14:
        raise HTTPException(404)
    quizzes = week_quizzes(db, week)
    rows = []
    for q in quizzes:
        atts = logic.attempts_of(db, q, user)
        rows.append({'quiz': q, 'state': logic.quiz_state(q), 'used': len(atts), 'allowed': logic.attempts_allowed(db, q, user),
                     'best': logic.best_attempt(atts), 'attempts': atts, 'visible': logic.results_visible(q)})
    tasks = [t for t in logic.tasks_for(db, user) if t.week == week]
    subs = {s.task_id: s for s in db.scalars(select(Submission).where(Submission.user_id == user.id))}
    feedback = list(db.scalars(select(Feedback).where(Feedback.student_id == user.id, Feedback.week == week).order_by(Feedback.created_at.desc())))
    return render(request, 'student/week.html', user=user, week=week, graded=[r for r in rows if r['quiz'].kind == 'graded'],
                  practice=[r for r in rows if r['quiz'].kind == 'practice'], tasks=tasks, subs=subs, feedback=feedback)


def get_quiz(db, quiz_id):
    quiz = db.get(Quiz, quiz_id)
    if not quiz or not quiz.present:
        raise HTTPException(404)
    return quiz


@router.get('/quiz/{quiz_id}')
def quiz_page(quiz_id: int, request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    quiz = get_quiz(db, quiz_id)
    state = logic.quiz_state(quiz)
    atts = logic.attempts_of(db, quiz, user)
    allowed = logic.attempts_allowed(db, quiz, user)
    ctx = dict(user=user, quiz=quiz, state=state, attempts=atts, used=len(atts), allowed=allowed, visible=logic.results_visible(quiz))
    if quiz.kind == 'practice' and state == 'open' and len(atts) < allowed:
        seed = secrets.randbelow(10 ** 6)
        ctx.update(questions=quizfmt.public_quiz(quiz.content, seed), action=f'/student/practice/{quiz.id}', attempt=None)
    return render(request, 'student/quiz.html', **ctx)


@router.post('/quiz/{quiz_id}/start')
def start(quiz_id: int, request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    quiz = get_quiz(db, quiz_id)
    if quiz.kind != 'graded':
        raise HTTPException(400, 'Practice sets have no start step.')
    a = logic.start_attempt(db, quiz, user)
    audit(db, request, user, 'attempt_start', f'attempt:{a.id}', quiz=quiz.key, number=a.number)
    db.commit()
    return RedirectResponse(f'/student/attempt/{a.id}', status_code=303)


def own_attempt(db, attempt_id, user):
    a = db.get(Attempt, attempt_id)
    if not a or a.user_id != user.id:
        raise HTTPException(404)
    return a


@router.get('/attempt/{attempt_id}')
def attempt_page(attempt_id: int, request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    a = own_attempt(db, attempt_id, user)
    quiz = a.quiz
    if a.status == 'in_progress':
        ok, why = logic.can_submit(a, quiz)
        if not ok:
            raise HTTPException(403, why)
        return render(request, 'student/quiz.html', user=user, quiz=quiz, state='open', attempt=a, deadline=logic.deadline_of(a),
                      questions=quizfmt.public_quiz(a.snapshot, a.seed), action=f'/student/attempt/{a.id}/submit',
                      attempts=[], used=0, allowed=0, visible=False)
    visible = logic.results_visible(quiz) and a.status == 'submitted'
    qs = {q['id']: q for q in a.snapshot['questions']}
    return render(request, 'student/result.html', user=user, quiz=quiz, attempt=a, visible=visible, qs=qs,
                  public={q['id']: quizfmt.public_question(q, a.seed) for q in a.snapshot['questions']})


@router.post('/attempt/{attempt_id}/submit')
async def submit(attempt_id: int, request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    a = own_attempt(db, attempt_id, user)
    ok, why = logic.can_submit(a, a.quiz)
    if not ok:
        raise HTTPException(403, why)
    form = await request.form()
    logic.record_answers(db, a, {k: form.getlist(k) for k in form.keys()})
    audit(db, request, user, 'attempt_submit', f'attempt:{a.id}', quiz=a.quiz.key, score=a.score, max=a.max_score)
    db.commit()
    flash(request, 'Your answers were submitted.')
    return RedirectResponse(f'/student/attempt/{a.id}', status_code=303)


@router.post('/practice/{quiz_id}')
async def practice(quiz_id: int, request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    quiz = get_quiz(db, quiz_id)
    form = await request.form()
    a = logic.submit_practice(db, quiz, user, {k: form.getlist(k) for k in form.keys()})
    db.commit()
    return RedirectResponse(f'/student/attempt/{a.id}', status_code=303)


# ---------------- tasks ----------------

@router.get('/tasks')
def tasks_page(request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    tasks = logic.tasks_for(db, user)
    subs = {s.task_id: s for s in db.scalars(select(Submission).where(Submission.user_id == user.id))}
    return render(request, 'student/tasks.html', user=user, tasks=tasks, subs=subs, now=now(), effective_grade=logic.effective_grade)


def visible_task(db, task_id, user):
    from ..models import Task
    t = db.get(Task, task_id)
    if not t or not logic.task_visible(t, user):
        raise HTTPException(404)
    return t


@router.get('/task/{task_id}')
def task_page(task_id: int, request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    task = visible_task(db, task_id, user)
    sub = db.scalar(select(Submission).where(Submission.task_id == task.id, Submission.user_id == user.id))
    return render(request, 'student/task.html', user=user, task=task, sub=sub, blocked=logic.submission_blocked(task, sub),
                  now=now(), effective_grade=logic.effective_grade)


@router.post('/task/{task_id}')
async def submit_task(task_id: int, request: Request, text: str = Form(''), files: list[UploadFile] = File(default=[]),
                      user=Depends(require_student), db: Session = Depends(get_db)):
    task = visible_task(db, task_id, user)
    sub = db.scalar(select(Submission).where(Submission.task_id == task.id, Submission.user_id == user.id).with_for_update())
    blocked = logic.submission_blocked(task, sub)
    errors = [blocked] if blocked else []
    uploads = []
    if not errors:
        if not task.allow_files:
            files = []
        uploads, errors = await logic.read_uploads(files)
    if not errors and not text.strip() and not uploads and not (sub and sub.files):
        errors = ['Write something or attach at least one file.']
    if errors:
        return render(request, 'student/task.html', status_code=400, user=user, task=task, sub=sub, blocked=blocked, errors=errors,
                      text=text, now=now(), effective_grade=logic.effective_grade)
    t = now()
    if not sub:
        sub = Submission(task_id=task.id, user_id=user.id)
        db.add(sub)
        db.flush()
    sub.text = text[:100000]
    sub.submitted_at = t
    sub.is_late = bool(task.due_at and t > task.due_at)
    if uploads:
        logic.remove_files(sub)
        for name, data in uploads:
            logic.store_file(sub, name, data)
    audit(db, request, user, 'task_submit', f'submission:{sub.id}', task=task.id, files=len(sub.files), late=sub.is_late)
    db.commit()
    flash(request, 'Your work was submitted.' + (' It is marked late.' if sub.is_late else ''))
    return RedirectResponse(f'/student/task/{task.id}', status_code=303)


@router.get('/feedback')
def feedback_page(request: Request, user=Depends(require_student), db: Session = Depends(get_db)):
    items = list(db.scalars(select(Feedback).where(Feedback.student_id == user.id).order_by(Feedback.created_at.desc())))
    subs = [s for s in db.scalars(select(Submission).where(Submission.user_id == user.id)) if s.feedback or s.graded_at]
    atts = [a for a in db.scalars(select(Attempt).where(Attempt.user_id == user.id, Attempt.feedback.is_not(None)))
            if logic.results_visible(a.quiz) and a.status == 'submitted']
    page = render(request, 'student/feedback.html', user=user, items=items, subs=subs, atts=atts, effective_grade=logic.effective_grade)
    for f in items:
        if not f.read_at:
            f.read_at = now()
    db.commit()
    return page
