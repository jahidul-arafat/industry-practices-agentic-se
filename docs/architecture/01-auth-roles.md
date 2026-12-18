# LLD: authentication, roles and course scope

**Modules**: `security.py` (sessions, CSRF, guards), `routes/auth.py`, `courses.py`, `scope.py`, `models.User`, `CourseMember`.
**Tables**: `users`, `course_members`, `email_tokens`, `login_failures`, `audit_log`.

**Roles**: platform `admin`; per course `faculty`, `ta`, `student` (one account, many courses). `require_student`,
`require_staff` (faculty or admin; a TA reads and marks only, via `GRADING_POSTS`), `require_admin`. `scoped()` resolves the
object's course and enters it, so a URL id from another course is refused.

**Login flow**: form POST → rate limit (`login_failures`) → Argon2 verify → session (user id, session version, CSRF token)
→ role home. Demo accounts cannot log in with a password. `session_version` ends every session on password change or
"log out everywhere".

**Read-only rule**: a past or archived term makes its courses read-only (`read_only_guard`); since 2.4 staff may still mark
until the term's "grading until" date (term end + 14 days).

**Failures and limits**: unknown user and wrong password look the same; locked after repeated failures; every
state-changing request needs the CSRF token; the owner admin account cannot be demoted or deleted.
