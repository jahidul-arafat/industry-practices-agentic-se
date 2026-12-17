# Course LMS: details and operations

The LMS is a small Python web app (FastAPI, server-rendered pages, no JavaScript) with a PostgreSQL 17 database.
Practice sets live in this repo; graded quizzes live in the private repo `agentic-se-assessments` ([assessments](../docs/assessments.md)).
The **database** keeps people, lock state, attempts, grades, tasks, files and the audit log.

## Features

**Student portal**

- Dashboard: what is open now, deadlines, and a week-by-week table for the whole semester (graded quiz, practice, home tasks, feedback).
- Graded quiz: opens only when a teacher unlocks it (and inside its window, if one is set). Starting an attempt uses it.
- Practice sets: up to 3 per week, 5 attempts each, score and explanations straight away.
- Home tasks: text plus up to 3 files (10 MB each; pdf, docx, pptx, xlsx, zip, png, jpg, txt, md, py, js, ts, java, ipynb). Resubmit until graded.
- Feedback and grades; change password.

**Teacher portal** (roles `faculty` and `admin`)

- Dashboard: class overview (students × weeks), quiz statistics, work waiting for grading, storage used, grade book CSV.
- Students: add one, import a CSV (`student_id,name,email,username[,team]`), edit, deactivate, reset any student's password.
- Quizzes: lock and unlock, open and close times, 1 or 2 attempts, an extra attempt for one student, results now or after release,
  reseal (lock again, optionally void all attempts, with a reason), preview as a student, per-question statistics.
- Scripts: see any attempt with the key, mark written answers (and override any mark), feedback per answer and overall, void an attempt.
- Downloads: one attempt or one student's whole record as PDF or HTML; a quiz as CSV or ZIP (CSV + every script); a task as ZIP (CSV + every file).
- Home tasks: to everyone, a team or one student, with a due date and a late policy (accept, accept with a penalty, or refuse).
- Feedback notes to a student; audit log of sensitive actions.
- Admin only: add teachers, reset their passwords, sync quiz content.

**Security:** argon2 password hashes, random first passwords and a forced change at first login, signed httpOnly cookies
(secure in production), CSRF tokens on every form, login rate limit (5 failures per username, 30 per address, per 15 minutes),
strict security headers, and an audit log. Answer keys never reach a student's browser before they submit.

## Local run and tests

From the `lms/` folder, with Docker running:

```bash
docker compose up --build -d
```

```bash
docker compose --profile test run --rm --build test
```

The first command serves http://localhost:8110 with its own database and the made-up graded quizzes in `tests/fixtures/assessments`
(set `ASSESSMENTS_DIR` to your clone of the private repo to see the real ones). The second runs the tests (auth, permissions,
locks and attempt limits, reseal, reset, grading of every question type, uploads, CSV import, downloads) against a separate test database.
To make a local account: `docker compose exec -T app python -m app.cli create-user --role admin --username me --name "Me"` (prints the username and a first password).

## Content updates

- **Graded quizzes and practice sets 2–3** (private): commit them to `agentic-se-assessments`, then run `tools/sync_assessments.sh` from this repo.
  It checks them, copies them with rsync over SSH to `/opt/agentic-se/assessments` (mode 700) and imports them. No image rebuild.
- **Practice set 1** (public): change `weeks/week-NN/practice/set-1.json`, run `python3 tools/check_quiz.py`, then build and deploy a new
  image (it carries the practice sets): see [Release](#release). The app syncs content when it starts.

The app reads graded quizzes and practice sets 2–3 only from `ASSESSMENTS_DIR` (`/assessments` in the container) and ignores them among the public files.
A sync never changes lock state, attempt limits or attempts. New quizzes arrive locked. Each attempt keeps a copy of the questions it was
answered against, so editing a quiz later never changes old scores. An admin can also press **Sync content now** on the Admin page.

## Release

From the repo root on the Mac (builder `agentic-se`):

```bash
docker buildx build --builder agentic-se --platform linux/amd64,linux/arm64 -f lms/Dockerfile --target base -t jahidularafat/agentic-se-lms:VERSION -t jahidularafat/agentic-se-lms:latest --push .
```

## The server

OrangeAIServer (62.171.148.12), folder `/opt/agentic-se/` (root only):

| Path | What |
|---|---|
| `docker-compose.yml`, `.env` | from [deploy/](deploy/); `.env` holds the secrets (chmod 600) |
| `pgdata/`, `uploads/` | database files and submitted files |
| `assessments/` | the private graded quizzes (mode 700, owned by the app user), filled by `tools/sync_assessments.sh` |
| `backups/` | nightly `pg_dump` at 02:30, kept 7 days; `backup.log` records sizes and disk use |
| `initial-credentials.txt` | the first teacher passwords (chmod 600); delete it once both teachers have logged in |

The app listens on 127.0.0.1:8110; host nginx serves `agentic-se.62-171-148-12.sslip.io` with a Let's Encrypt certificate
(site file in [deploy/](deploy/nginx-agentic-se.conf), TLS added by `certbot --nginx`). Memory limits: app 384 MB, database 256 MB.

Useful commands (in `/opt/agentic-se`):

```bash
docker compose ps
docker compose logs --tail 50 app
docker compose exec -T app python -m app.cli reset-password --username NAME >> /root/new-password.txt
```

Restore a backup (stops the app first):

```bash
docker compose stop app && docker compose exec -T db pg_restore -U lms -d lms --clean --if-exists < backups/lms-YYYY-MM-DD_HHMM.dump && docker compose start app
```

[← LMS](README.md) · [Course home](../README.md)
