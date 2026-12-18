"""LMS-native course discussions and questions (2.1): replaces asking on GitHub or in outside chats for ordinary course talk.

Visibility: a thread is for the whole course, or for one team (that team and the teaching staff only). Hidden threads and
posts are kept for the record but shown only to staff. Private feedback on work stays on the work (Feedback, submissions);
it never appears here.
"""
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .ctx import course_id as cid
from .models import Post, Thread, User, now

KINDS = {'question': 'Question', 'discussion': 'Discussion'}


class PostError(Exception):
    pass


def is_staff(user: User):
    return user.is_grader          # faculty, TA or admin in this course


def visible_filter(user: User, team):
    if is_staff(user):
        return Thread.course_id == cid()
    conds = [Thread.team.is_(None)]
    if team:
        conds.append(Thread.team == team)
    return (Thread.course_id == cid()) & Thread.hidden.is_(False) & or_(*conds)


def threads(db: Session, user: User, team, kind=None, week=None, unanswered=False):
    q = select(Thread).where(visible_filter(user, team))
    if kind in KINDS:
        q = q.where(Thread.kind == kind)
    if week:
        q = q.where(Thread.week == week)
    if unanswered:
        q = q.where(Thread.kind == 'question', Thread.answered.is_(False))
    return list(db.scalars(q.order_by(Thread.pinned.desc(), Thread.last_post_at.desc()).limit(200)))


def reply_counts(db: Session, ids):
    if not ids:
        return {}
    return dict(db.execute(select(Post.thread_id, func.count() - 1).where(Post.thread_id.in_(ids), Post.hidden.is_(False))
                           .group_by(Post.thread_id)).all())


def get(db: Session, user: User, team, thread_id):
    t = db.scalar(select(Thread).where(Thread.id == thread_id, visible_filter(user, team)))
    return t


def _text(s, lo, hi, what):
    s = (s or '').strip()
    if len(s) < lo:
        raise PostError(f'{what} is too short.')
    return s[:hi]


def create(db: Session, user: User, team, title, body, kind='question', week=None, team_only=False):
    title = _text(title, 3, 200, 'The title')
    body = _text(body, 1, 20000, 'The message')
    if kind not in KINDS:
        kind = 'question'
    if team_only and not team:
        raise PostError('You are not in a team, so you cannot start a team-only thread.')
    t = Thread(course_id=cid(), author_id=user.id, kind=kind, title=title, week=week or None, team=team if team_only else None,
               answered=False, last_post_at=now())
    t.posts.append(Post(author_id=user.id, body=body))
    db.add(t)
    db.flush()
    return t


def reply(db: Session, user: User, thread: Thread, body):
    if thread.locked and not is_staff(user):
        raise PostError('This thread is closed for replies.')
    body = _text(body, 1, 20000, 'The reply')
    p = Post(thread_id=thread.id, author_id=user.id, body=body)
    db.add(p)
    thread.last_post_at = now()
    if thread.kind == 'question' and is_staff(user):
        thread.answered = True
    db.flush()
    return p


def edit(db: Session, user: User, post: Post, body):
    if post.author_id != user.id:
        raise PostError('You can edit only your own posts.')
    if post.thread.locked and not is_staff(user):
        raise PostError('This thread is closed.')
    post.body = _text(body, 1, 20000, 'The message')
    post.edited_at = now()
    return post


def moderate(db: Session, user: User, thread: Thread, action, post: Post | None = None):
    """Teaching staff only: pin, unpin, lock, unlock, hide, unhide (thread or post), answered, unanswered."""
    if not is_staff(user):
        raise PostError('Only teaching staff can do this.')
    if post is not None:
        if action not in ('hide', 'unhide'):
            raise PostError('Unknown action.')
        post.hidden = action == 'hide'
        return
    flags = {'pin': ('pinned', True), 'unpin': ('pinned', False), 'lock': ('locked', True), 'unlock': ('locked', False),
             'hide': ('hidden', True), 'unhide': ('hidden', False), 'answered': ('answered', True), 'unanswered': ('answered', False)}
    if action not in flags:
        raise PostError('Unknown action.')
    setattr(thread, *flags[action])


def unanswered_count(db: Session):
    return db.scalar(select(func.count()).select_from(Thread).where(Thread.course_id == cid(), Thread.kind == 'question',
                                                                     Thread.answered.is_(False), Thread.hidden.is_(False))) or 0
