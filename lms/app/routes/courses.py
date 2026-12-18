"""My courses (everyone's home in 2.0), entering a course, joining by code, the student's record across terms, and course logos."""
import os
import re

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import config, courses, ctx, grades, logic
from ..db import get_db
from ..models import Attempt, Course, Quiz, Submission, Task, User
from ..security import audit, csrf_protect, flash, require_user, switch_course
from ..web import render

router = APIRouter(dependencies=[Depends(csrf_protect)])
STATIC = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static')
LOGO_EXT = ('.png', '.jpg', '.jpeg', '.webp')     # no SVG: it can carry scripts


def pending_counts(db: Session, cids):
    """Work waiting for a teacher per course: written answers to mark plus submissions without a grade."""
    if not cids:
        return {}
    out = {c: 0 for c in cids}
    for c, n in db.execute(select(Quiz.course_id, func.count(Attempt.id)).join(Quiz, Quiz.id == Attempt.quiz_id)
                           .where(Quiz.course_id.in_(cids), Attempt.status == 'submitted', Attempt.needs_grading.is_(True))
                           .group_by(Quiz.course_id)):
        out[c] += n
    for c, n in db.execute(select(Task.course_id, func.count(Submission.id)).join(Task, Task.id == Submission.task_id)
                           .where(Task.course_id.in_(cids), Submission.grade.is_(None)).group_by(Task.course_id)):
        out[c] += n
    return out


def student_summary(db: Session, user: User, course: Course):
    """What a student sees of one course: released results only."""
    with ctx.using(course.id):
        user.__dict__.pop('_mcache', None)
        weights, res = grades.compute(db, [user], for_student=True)
        mine = res[user.id]
        quizzes = list(db.scalars(select(Quiz).where(Quiz.course_id == course.id, Quiz.kind == 'graded', Quiz.present.is_(True))
                                  .order_by(Quiz.week, Quiz.key)))
        rows = []
        for q in quizzes:
            atts = [a for a in db.scalars(select(Attempt).where(Attempt.quiz_id == q.id, Attempt.user_id == user.id,
                                                              logic.graded_attempt_filter()))]
            if not atts:
                continue
            if logic.results_visible(q):
                marked = [a for a in atts if not a.needs_grading]       # same rule as the grade book: best MARKED attempt
                best = max(marked, key=lambda a: a.percent) if marked else None
                rows.append({'title': q.title, 'result': f'{best.percent}%' if best else 'awaiting marking'})
            else:
                rows.append({'title': q.title, 'result': 'awaiting release'})
        tasks = []
        for s in db.scalars(select(Submission).join(Task, Task.id == Submission.task_id)
                            .where(Task.course_id == course.id, Submission.user_id == user.id).order_by(Task.due_at)):
            g = logic.effective_grade(s)
            tasks.append({'title': s.task.title, 'result': f'{g:g} / {s.task.max_points:g}' if g is not None else 'not graded yet'})
        m = user.membership('student', course.id)
    return {'course': course, 'to_date': mine['to_date'], 'final': mine['final'], 'quizzes': rows, 'tasks': tasks,
            'student_id': (m.student_id if m else None) or user.student_id_default, 'team': m.team if m else None,
            'phase': courses.course_phase(course)}


@router.get('/courses')
def my_courses_page(request: Request, user=Depends(require_user), db: Session = Depends(get_db)):
    items = courses.my_courses(db, user)
    staff_ids = [c.id for c, roles in items if {'faculty', 'ta'} & set(roles)]
    return render(request, 'courses.html', user=user, groups=courses.grouped(items), pending=pending_counts(db, staff_ids),
                  current=ctx.course_id(), is_admin=user.has('admin'), n_all=db.query(Course).count(),
                  can_join=courses.join_blocked(db, user) is None)


@router.get('/c/{cid}')
def enter(cid: int, request: Request, to: str = '', user=Depends(require_user), db: Session = Depends(get_db)):
    c = db.get(Course, cid)
    if not c:
        raise HTTPException(404)
    roles = user.course_roles(cid)
    if not roles and not user.has('admin'):
        raise HTTPException(403, 'You are not part of this course.')
    if c.status == 'draft' and not ({'faculty', 'ta'} & roles or user.has('admin')):
        raise HTTPException(403, 'This course is not open to students yet.')
    switch_course(request, db, cid)
    request.session.pop('view_as', None)
    if to == 'student' and 'student' in roles:
        return RedirectResponse('/student', status_code=303)
    if to == 'teacher' or {'faculty', 'ta'} & roles or (user.has('admin') and 'student' not in roles):
        return RedirectResponse('/teacher', status_code=303)
    return RedirectResponse('/student', status_code=303)


@router.post('/courses/join')
def join(request: Request, code: str = Form(''), user=Depends(require_user), db: Session = Depends(get_db)):
    code = re.sub(r'[^A-Za-z0-9]', '', code).upper()[:16]
    c = db.scalar(select(Course).where(Course.join_code == code)) if code else None
    why = courses.join_blocked(db, user, c if c and c.status == 'active' else None)
    if why:
        raise HTTPException(403, why)
    if not c or c.status != 'active' or c.read_only():
        flash(request, 'That join code is not right, or the course is not open. Ask your teacher.', 'error')
        return RedirectResponse('/courses', status_code=303)
    m, created = courses.enrol(db, user, c.id, 'student')
    audit(db, request, user, 'course_join', f'course:{c.id}', code=c.code, created=created)
    db.commit()
    flash(request, f'You are now in {c.code} {c.title} ({c.term.name}).' if created else f'You were already in {c.code}.')
    return RedirectResponse(f'/c/{c.id}?to=student', status_code=303)


def _student_courses(db, user):
    items = [(c, r) for c, r in courses.my_courses(db, user) if 'student' in r]
    return [(label, [(t, [student_summary(db, user, c) for c, _ in rows]) for t, rows in terms])
            for label, terms in courses.grouped(items)]


@router.get('/record')
def record(request: Request, user=Depends(require_user), db: Session = Depends(get_db)):
    return render(request, 'record.html', user=user, groups=_student_courses(db, user))


@router.get('/record.pdf')
def record_pdf(request: Request, user=Depends(require_user), db: Session = Depends(get_db)):
    from ..exports import unofficial_record_pdf
    pdf = unofficial_record_pdf(user, _student_courses(db, user), site=request.state.site_name if hasattr(request.state, 'site_name') else None)
    audit(db, request, user, 'record_pdf', f'user:{user.id}')
    db.commit()
    return Response(pdf, media_type='application/pdf',
                    headers={'Content-Disposition': 'attachment; filename="unofficial-record.pdf"', 'Cache-Control': 'no-store'})


@router.get('/favicon.ico', include_in_schema=False)
def favicon():
    return FileResponse(os.path.join(STATIC, 'orangebd-logo.png'), media_type='image/png', headers={'Cache-Control': 'public, max-age=86400'})


@router.get('/brand/course/{cid}/{name}')
def course_logo(cid: int, name: str, db: Session = Depends(get_db)):
    """A course logo: one of the built-in logos, or one uploaded for the course."""
    c = db.get(Course, cid)
    if not c or name not in ((c.branding or {}).get('logos') or []):
        raise HTTPException(404)
    return _logo_file(name, os.path.join(config.UPLOAD_DIR, '_branding', f'course-{cid}'))


@router.get('/brand/site/{name}')
def site_logo(name: str):
    from .. import policy
    if name != (policy.get('site') or {}).get('logo'):
        raise HTTPException(404)
    return _logo_file(name, os.path.join(config.UPLOAD_DIR, '_branding', 'site'))


def _logo_file(name, folder):
    if not re.fullmatch(r'[A-Za-z0-9._-]+', name) or not name.lower().endswith(LOGO_EXT):
        raise HTTPException(404)
    for base in (folder, STATIC):
        p = os.path.join(base, name)
        if os.path.isfile(p):
            return FileResponse(p, headers={'Cache-Control': 'public, max-age=3600'})
    raise HTTPException(404)
