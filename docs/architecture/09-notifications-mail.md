# LLD: notifications, e-mail, reminders and the digest

**Modules**: `notifications.py`, `automation.py` (reminders), `mailer.py`, `invitations.py`, `digest.py`, `jobs.py` (RQ),
`worker.py` (scheduler loop), `tasks.py` (jobs).
**Tables**: `notifications`, `email_log` (never the body), `team_invites`, `demo_mail`.

**Flows**: an event (invitation, release, reminder) → a notification row (idempotent per key) → e-mail job queued after the
commit → the worker sends through Gmail SMTP (or Mailpit locally); demo addresses are captured, and `demo.example` is refused
before SMTP. Reminders run every few minutes for courses that turned them on; e-mail only to verified addresses. The daily
digest goes to its configured recipient only.

**Failures**: a failed e-mail is logged and retried; the in-app notification always exists; an address outside the allow
list is skipped.
