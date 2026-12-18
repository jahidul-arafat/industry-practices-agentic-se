"""2.3: the notification centre. Notifications are the rows automation.notify writes (reminders, team invitations and answers).
A notification is only a pointer: marking it read never completes or changes the activity it points to. Those that still ask
for something (an open invitation, a team still missing, a reflection not yet submitted) stay "action required" until done."""
from sqlalchemy import func, select

from . import ctx
from .models import Course, Notification

CATEGORY = {'notice': 'academic', 'team_invite': 'teams', 'team_answer': 'teams', 'team': 'teams', 'form': 'academic', 'peer': 'academic'}
TITLE = {'notice': 'Notice', 'team_invite': 'Team invitation', 'team_answer': 'Team invitation answered', 'team': 'Team needed',
         'form': 'Reflection or document due', 'peer': 'Peer feedback due'}
ACTION_KINDS = ('team_invite', 'team', 'form', 'peer')
FILTERS = [('all', 'All'), ('action', 'Action required'), ('unread', 'Unread'), ('teams', 'Teams'), ('academic', 'Academic')]


def unread_count(db, user):
    return db.scalar(select(func.count()).select_from(Notification).where(Notification.user_id == user.id, Notification.read_at.is_(None))) or 0


def still_open(db, n, user):
    from . import automation
    if n.kind not in ACTION_KINDS or not n.course_id:
        return False
    if n.kind == 'team_invite':
        from .models import TeamInvite
        try:
            inv = db.get(TeamInvite, int(n.key.split(':')[1]))
        except (ValueError, IndexError):
            return False
        return bool(inv and inv.status == 'pending' and inv.to_user_id == user.id)
    with ctx.using(n.course_id):
        return automation.still_needed(db, n, user)


def listing(db, user, which='all', limit=100):
    rows = list(db.scalars(select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc()).limit(300)))
    codes = dict(db.execute(select(Course.id, Course.code)).all())
    out = []
    for n in rows:
        item = {'n': n, 'category': CATEGORY.get(n.kind, 'academic'), 'title': TITLE.get(n.kind, 'Notice'), 'course': codes.get(n.course_id),
                'action': still_open(db, n, user)}
        if which == 'action' and not item['action']:
            continue
        if which == 'unread' and n.read_at:
            continue
        if which in ('teams', 'academic') and item['category'] != which:
            continue
        out.append(item)
        if len(out) >= limit:
            break
    return out
