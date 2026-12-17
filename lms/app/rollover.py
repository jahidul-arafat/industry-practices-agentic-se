"""New-semester rollover: archive the finished semester as a read-only ZIP, then start a clean one with the same content.

The archive holds the grade spreadsheet and grade book, every quiz's results and scripts, every task's submissions
(with their files), feedback, announcements, the people list and the audit log. Only after the ZIP is written and
checked is anything removed from the live database.
"""
import csv
import io
import os
import re
import zipfile

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config, exports, grades, logic, policy, settings
from .models import (AIJob, Announcement, Archive, Attempt, AttemptGrant, AuditLog, EmailToken, Feedback, Quiz, Submission, Task,
                     User, now)
from .security import audit


def _csv(rows):
    buf = io.StringIO()
    w = exports.SafeWriter(buf)
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def build_archive(db: Session, label):
    os.makedirs(config.ARCHIVE_DIR, exist_ok=True)
    safe = re.sub(r'[^A-Za-z0-9._-]+', '-', label).strip('-') or 'semester'
    path = os.path.join(config.ARCHIVE_DIR, f'{safe}-{now().strftime("%Y%m%d-%H%M%S")}.zip')
    counts = {}
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        root = f'agentic-se-{safe}'
        z.writestr(f'{root}/README.txt', f'Archive of semester {label}, made {now().isoformat()}. Read-only record: grades, scripts, submissions.\n')
        z.writestr(f'{root}/grades.xlsx', grades.xlsx(db))
        z.writestr(f'{root}/gradebook.csv', exports.gradebook_csv(db))
        users = list(db.scalars(select(User).order_by(User.id)))
        z.writestr(f'{root}/people.csv', _csv([['username', 'email', 'name', 'student_id', 'roles', 'team', 'section', 'active', 'preview', 'last_login']]
                                              + [[u.username, u.email, u.full_name, u.student_id, ','.join(u.roles), u.team, u.section, u.active,
                                                  u.is_preview, u.last_login_at] for u in users]))
        quizzes = list(db.scalars(select(Quiz).order_by(Quiz.key)))
        for q in quizzes:
            if db.scalar(select(Attempt.id).where(Attempt.quiz_id == q.id).limit(1)):
                z.writestr(f'{root}/quizzes/{exports.slug(q.key)}.zip', exports.quiz_zip(db, q))
        tasks = list(db.scalars(select(Task).order_by(Task.id)))
        for t in tasks:
            z.writestr(f'{root}/tasks/task-{t.id}-{exports.slug(t.title)}.zip', exports.task_zip(db, t))
        fb = list(db.scalars(select(Feedback).order_by(Feedback.id)))
        z.writestr(f'{root}/feedback.csv', _csv([['student', 'author', 'week', 'at', 'text']] + [
            [db.get(User, f.student_id).username, f.author.username if f.author else '', f.week, f.created_at, f.text] for f in fb]))
        ann = list(db.scalars(select(Announcement).order_by(Announcement.id)))
        z.writestr(f'{root}/announcements.csv', _csv([['at', 'title', 'target', 'team', 'body']] + [[a.created_at, a.title, a.target, a.target_team, a.body] for a in ann]))
        logs = list(db.scalars(select(AuditLog).order_by(AuditLog.id)))
        z.writestr(f'{root}/audit.csv', _csv([['at', 'actor', 'action', 'target', 'detail', 'ip']] + [
            [x.at, x.actor.username if x.actor else '', x.action, x.target, x.detail, x.ip] for x in logs]))
        counts = {'attempts': db.query(Attempt).count(), 'submissions': db.query(Submission).count(), 'tasks': len(tasks),
                  'quizzes': len(quizzes), 'students': sum(1 for u in users if u.is_student and not u.is_preview)}
    with zipfile.ZipFile(path) as z:          # check the archive before anything is deleted
        if z.testzip() is not None:
            raise RuntimeError('the archive did not verify')
    os.chmod(path, 0o440)
    return path, counts


def rollover(db: Session, request, actor, new_label):
    old_label = policy.get('course').get('semester_label') or 'semester'
    path, counts = build_archive(db, old_label)
    arch = Archive(label=old_label, created_by=actor.id, path=path, size=os.path.getsize(path), counts=counts)
    db.add(arch)
    db.flush()
    # clean the live data (the content, people and settings stay)
    for s in db.scalars(select(Submission)):
        logic.remove_files(s)
    db.flush()
    for model in (Attempt, AttemptGrant, Submission, Task, Feedback, Announcement, AIJob, EmailToken):
        db.query(model).delete()
    for q in db.scalars(select(Quiz)):
        q.locked, q.opens_at, q.closes_at, q.results_released, q.ai_enabled = True, None, None, False, False
    n_students = 0
    for u in db.scalars(select(User).where(User.class_member(), User.active.is_(True))):
        u.active = False
        u.session_version += 1
        n_students += 1
    course = policy.get('course', db)
    course['semester_label'] = new_label
    policy.put(db, 'course', course, actor)
    settings.put(db, 'semester', {'start': None, 'end': None}, actor)
    dg = settings.get(db, 'digest')
    dg['last_sent'] = None
    settings.put(db, 'digest', dg, actor)
    policy.put(db, 'weeks', {}, actor)
    audit(db, request, actor, 'rollover', f'archive:{arch.id}', old=old_label, new=new_label, counts=counts, students_deactivated=n_students)
    db.commit()
    return arch
