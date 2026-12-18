"""The daily digest for the course coordinator (Shamim): last 24 hours, grading queue, students at risk,
quiz statistics and a short AI summary (or a plain summary when the model is not available)."""
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import ai, logic, settings
from .models import Attempt, AuditLog, Quiz, Submission, Task, User, now
from .web import fmt_dt, tz
from .ctx import course_id as cid


def semester_week(db, day=None):
    sem = settings.get(db, 'semester')
    if not sem.get('start'):
        return None
    day = day or now().astimezone(tz()).date()
    start = date.fromisoformat(sem['start'])
    return (day - start).days // 7 + 1 if day >= start else None


def in_semester(db, day=None):
    sem = settings.get(db, 'semester')
    if not sem.get('start') or not sem.get('end'):
        return False
    day = day or now().astimezone(tz()).date()
    return date.fromisoformat(sem['start']) <= day <= date.fromisoformat(sem['end'])


def build(db: Session, use_ai=True):
    t = now()
    since = t - timedelta(hours=24)
    students = list(db.scalars(select(User).where(User.class_member(), User.active.is_(True))))
    ids = [s.id for s in students] or [-1]
    logins = db.scalar(select(func.count(func.distinct(AuditLog.actor_id))).where(AuditLog.action == 'login', AuditLog.at > since, AuditLog.actor_id.in_(ids)))
    in_q = Attempt.quiz_id.in_(select(Quiz.id).where(Quiz.course_id == cid()))          # this course only
    in_t = Submission.task_id.in_(select(Task.id).where(Task.course_id == cid()))
    attempts = list(db.scalars(select(Attempt).where(in_q, Attempt.submitted_at > since, Attempt.user_id.in_(ids), Attempt.status == 'submitted')))
    subs_new = db.scalar(select(func.count()).select_from(Submission).where(in_t, Submission.submitted_at > since, Submission.user_id.in_(ids)))
    pend_a = list(db.scalars(select(Attempt).where(in_q, Attempt.needs_grading.is_(True), Attempt.status == 'submitted', Attempt.user_id.in_(ids)).order_by(Attempt.submitted_at)))
    pend_s = list(db.scalars(select(Submission).where(in_t, Submission.graded_at.is_(None), Submission.user_id.in_(ids)).order_by(Submission.submitted_at)))
    pending = [{'what': f'Quiz: {a.quiz.title}', 'who': a.user.full_name, 'when': fmt_dt(a.submitted_at)} for a in pend_a] + \
              [{'what': f'Assignment: {s.task.title}', 'who': s.user.full_name, 'when': fmt_dt(s.submitted_at)} for s in pend_s]
    risk = logic.at_risk(db, students, t)
    quizzes = []
    for q in db.scalars(select(Quiz).where(Quiz.course_id == cid(), Quiz.kind == 'graded', Quiz.present.is_(True)).order_by(Quiz.week)):
        st = logic.quiz_stats(db, q)
        quizzes.append({'title': q.title, 'state': logic.STATE_TEXT[logic.quiz_state(q)], 'n': st['students'],
                        'median': f'{st["median"]}%' if st['median'] is not None else '–'})
    headline = [('students active', logins or 0), ('quiz attempts', sum(1 for a in attempts if a.quiz.kind == 'graded')),
                ('practice attempts', sum(1 for a in attempts if a.quiz.kind == 'practice')), ('new submissions', subs_new or 0),
                ('to grade', len(pending)), ('at risk', len(risk))]
    facts = '\n'.join(f'{k}: {v}' for k, v in headline) + '\nAt risk: ' + '; '.join(f'{r["name"]}: {", ".join(r["reasons"])}' for r in risk[:10]) \
        + '\nQuizzes: ' + '; '.join(f'{q["title"]} {q["state"]}, {q["n"]} submitted, median {q["median"]}' for q in quizzes)
    summary, source = plain_summary(headline, risk), 'written by the portal'
    from . import policy
    if use_ai and policy.ai_on('digest'):
        try:
            summary, model = ai.summarise('You write a 3-4 sentence morning summary for a course coordinator. Use only the facts given. '
                                          'Lead with what needs action today. Plain English, no lists, no greetings.', facts)
            source = f'AI draft by {model}; check the tables below'
        except Exception:
            pass
    return {'day': t.astimezone(tz()).strftime('%A %d %B %Y'), 'week': semester_week(db), 'headline': headline, 'pending': pending[:30],
            'at_risk': risk[:30], 'quizzes': quizzes, 'summary': summary, 'summary_source': source}


def plain_summary(headline, risk):
    h = dict(headline)
    parts = [f'{h["students active"]} students were active, with {h["quiz attempts"]} quiz and {h["practice attempts"]} practice attempts '
             f'and {h["new submissions"]} new submissions.']
    parts.append(f'{h["to grade"]} items wait for grading.' if h['to grade'] else 'Nothing waits for grading.')
    if risk:
        parts.append(f'{len(risk)} students may need help, starting with {risk[0]["name"]}.')
    return ' '.join(parts)


def due(db: Session, t: datetime = None):
    """True when today's digest should go out now: in the semester, after the send time, not yet sent today."""
    cfg = settings.get(db, 'digest')
    if not cfg.get('enabled') or not cfg.get('recipients'):
        return False
    local = (t or now()).astimezone(tz())
    if not in_semester(db, local.date()):
        return False
    hh, mm = (int(x) for x in (cfg.get('time') or '08:00').split(':'))
    return (local.hour, local.minute) >= (hh, mm) and cfg.get('last_sent') != local.date().isoformat()
