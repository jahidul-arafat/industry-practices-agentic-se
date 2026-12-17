"""Course isolation for objects reached by ID (a quiz, attempt, task, submission, answer, announcement, AI job, file).

`scoped(db, Model, id, need)` loads the object and checks the user may act in its course: if so the current course switches
to it (so a teacher of two courses can follow any link), otherwise 403. A missing object returns None (the caller sends 404).
"""
from .models import AIJob, Announcement, Answer, Attempt, Quiz, Submission, SubmissionFile, Task
from .security import enter_course


def course_of(obj):
    if isinstance(obj, (Quiz, Task, Announcement, AIJob)):
        return obj.course_id
    if isinstance(obj, Attempt):
        return obj.quiz.course_id
    if isinstance(obj, Submission):
        return obj.task.course_id
    if isinstance(obj, Answer):
        return obj.attempt.quiz.course_id
    if isinstance(obj, SubmissionFile):
        return obj.submission.task.course_id
    raise TypeError(type(obj))


def scoped(db, model, oid, need='grader'):
    obj = db.get(model, oid)
    if obj is None:
        return None
    cid = course_of(obj)
    if cid is not None:
        enter_course(db, cid, need)
    return obj


def scoped_any(db, model, oid):
    """For pages both teachers and students reach (figures, files): a grader in the object's course, else a student in it."""
    from fastapi import HTTPException
    obj = db.get(model, oid)
    if obj is None:
        return None
    try:
        enter_course(db, course_of(obj), 'grader')
    except HTTPException:
        enter_course(db, course_of(obj), 'student')
    return obj
