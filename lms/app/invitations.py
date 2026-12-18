"""2.3: what happens around a team invitation besides the team rules (those stay in teams.py).

When a student invites a classmate, three things carry the invitation: the invitation record itself (the only thing that
counts), an in-app notification, and an email copy. The email is a convenience: it is queued after the invitation is saved,
it can fail or be skipped without touching the invitation, and its state is recorded honestly. Gmail SMTP tells us only
that the message was handed over ("sent"), never that it arrived, so the LMS never says "delivered".

Opening the email's link shows the invitation; only an explicit Accept button (a POST with the CSRF token) changes a team,
so link scanners and previews can never accept anything.
"""
import logging

from sqlalchemy import select

from . import config, mailer, policy
from .models import TeamInvite, User, now

log = logging.getLogger('lms.invitations')
MAX_EMAIL_ATTEMPTS = 5

EMAIL_TEXT = {'none': 'no email', 'queued': 'email queued', 'sent': 'email sent (handed to the mail server)',
              'failed': 'email failed', 'skipped': 'email not sent',
              'captured': 'email captured in the demo inbox (not sent)'}


def link(inv):
    return f'/invite/{inv.id}'


def notify_invited(db, inv):
    """The in-app notice for the invited student (the dashboard and the bell show it while it is open)."""
    from . import automation
    who = inv.from_user.full_name if inv.from_user else 'A classmate'
    automation.notify(db, inv.to_user, 'team_invite', f'invite:{inv.id}', f'{who} invited you to join {inv.team}.', link(inv), email=False)


def notify_answered(db, inv, accepted):
    from . import automation
    if inv.kind == 'invite' and inv.from_user:
        text = f'{inv.to_user.full_name} {"accepted" if accepted else "declined"} your invitation to {inv.team}.'
        automation.notify(db, inv.from_user, 'team_answer', f'answer:{inv.id}', text, '/student/team', email=False)


def prepare_email(db, inv):
    """Mark the email copy as queued (or say why not). Returns True when a send job should be queued after the commit."""
    to = inv.to_user.email if inv.to_user else None
    if inv.to_user and inv.to_user.demo_env_id:
        inv.email_status, inv.email_error = 'queued', None          # demo: captured in the demo inbox, never sent
        return True
    if not config.email_configured():
        inv.email_status, inv.email_error = 'skipped', 'Email is not set up on this server; the invitation is in the LMS.'
        return False
    if not to:
        inv.email_status, inv.email_error = 'skipped', 'This classmate has no email address on record; the invitation is in the LMS.'
        return False
    if inv.email_attempts >= MAX_EMAIL_ATTEMPTS:
        inv.email_status, inv.email_error = 'failed', f'Stopped after {MAX_EMAIL_ATTEMPTS} attempts.'
        return False
    inv.email_status, inv.email_error = 'queued', None
    return True


def queue_email(inv_id):
    from . import jobs
    jobs.enqueue('app.tasks.send_team_invite', inv_id, timeout=120)


def can_retry(inv):
    return inv.status == 'pending' and inv.kind == 'invite' and inv.email_status in ('failed', 'skipped') \
        and inv.email_attempts < MAX_EMAIL_ATTEMPTS and config.email_configured() and bool(inv.to_user and inv.to_user.email)


def subject(inv, course):
    who = inv.from_user.full_name if inv.from_user else 'A classmate'
    return f'{who} invited you to join {inv.team} in {course.get("name") or course.get("code")}'


def send(db, inv_id):
    """The worker's job: send the email copy once. Idempotent: a copy already handed over is never sent again, and an
    invitation that is no longer open is not emailed at all."""
    inv = db.scalar(select(TeamInvite).where(TeamInvite.id == inv_id).with_for_update())
    if inv is None:
        return 'gone'
    if inv.email_status == 'sent':
        return 'sent'
    if inv.status != 'pending':
        inv.email_status, inv.email_error = 'skipped', f'The invitation was {inv.status} before the email went out.'
        db.commit()
        return 'skipped'
    course = policy.get('course')
    who = inv.from_user.full_name if inv.from_user else 'A classmate'
    # a classmate's address is private: Reply-To only when the inviter ticked "let them reply to my email" (and it is verified)
    inviter_email = inv.from_user.email if inv.share_email and inv.from_user and inv.from_user.email_verified else None
    from . import teams
    from .web import fmt_dt
    r = teams.rules(db)
    inv.email_attempts += 1
    inv.email_at = now()
    try:
        result = mailer.send(inv.to_user.email, subject(inv, course), 'team_invite',
                             from_name=f'{who} via {mailer.site_name()}', reply_to=inviter_email,
                             name=inv.to_user.full_name.split()[0], inviter=who, team=inv.team,
                             course=f'{course.get("code")} · {course.get("name")}', capacity=r['max_size'],
                             members=len(teams.members(db, inv.team)), message=inv.message,
                             expires=fmt_dt(inv.expires_at) if inv.expires_at else None,
                             deadline=fmt_dt(teams.deadline(r)) if teams.deadline(r) else None, path=link(inv))
    except Exception as e:                                     # the invitation stays; only the copy failed
        inv.email_status, inv.email_error = 'failed', f'{type(e).__name__}: {str(e)[:200]}'
        db.commit()
        log.warning('team invitation %s: email failed (%s)', inv.id, type(e).__name__)
        return 'failed'
    if result == 'captured':
        inv.email_status, inv.email_error = 'captured', None
    elif result == 'skipped':
        inv.email_status, inv.email_error = 'skipped', 'Not sent: this address is not on the server\'s allow list.'
    else:
        inv.email_status, inv.email_error = 'sent', None
    db.commit()
    return inv.email_status
