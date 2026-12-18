# Orangebd LMS: details and operations

The LMS is a small Python web app (FastAPI, server-rendered pages, no JavaScript) with a PostgreSQL 17 database.
Practice sets live in this repo; graded quizzes live in the private repo `agentic-se-assessments` ([assessments](../docs/assessments.md)).
The **database** keeps people, lock state, attempts, grades, tasks, files and the audit log.

## 2.0: courses, terms and one account

- **Courses and terms.** A *term* (Admin → Terms: name, dates, order) holds course *offerings* (code, title, department, institution,
  status draft/active/archived, join code, logos). Everything else belongs to one course: quizzes, tasks, grades, announcements, feedback,
  weighting, calendar, teams, digest, AI jobs and the audit trail. A past or archived term makes its courses read-only: pages open, nothing
  changes, nothing is deleted. Admins browse every term on Admin → Courses; clone a course into a new term (structure, settings, quizzes
  and teachers; no students or results); reassign faculty; archive with password and typed confirmation.
- **One account, a role per course.** Membership is its own table (person, course, role faculty/TA/student, with the student ID, team and
  section of that course). The same person can be a student in one course and faculty in another; adding someone by email (one at a time,
  CSV or spreadsheet) links the existing account and never makes a second one. Admin is the only global role. Everyone lands on
  *My courses* (current, then past newest first, then upcoming), with work waiting to be marked per course for teachers. A person in one
  course goes straight into it, as before. Any URL of another course answers 403.
- **Bulk setup** (Admin → Bulk setup): the template [samples/bulk-setup-template.xlsx](samples/bulk-setup-template.xlsx) (also downloadable
  on the page) has a README sheet and the sheets Courses, Faculty and Students, each with an example row; CSV files named courses.csv,
  faculty.csv and students.csv work too. Upload gives a **dry run** that checks every row and shows create / update / link / unchanged /
  error; nothing is written until *Apply*. New terms are created from the term names. New faculty get an invitation email. Courses match
  by code + term and people by email, so uploading the same file twice changes nothing. Every run is audited and has a CSV report.
  [samples/bulk-setup-sample-3-courses.xlsx](samples/bulk-setup-sample-3-courses.xlsx) is a worked example (three courses with faculty).
- **Faculty course setup** (Teacher → Course setup): weeks or modules, how many, titles, dates, visibility and release per unit, streams,
  sections, teams; insights students read on their *Course* page (description, outcomes, CO–PO map, syllabus, schedule, reading,
  policies); default attempts and late penalty; AI on/off per feature within the admin's switches; the daily digest (each course has its
  own; course 1 keeps Shamim as the only recipient).
- **Quiz authoring and import** (Teacher → Quizzes): write quizzes and practice sets in the portal with all eight question types and
  figures, edit as JSON, or import a format-2 JSON file (with its figures) or the .xlsx question bank (template on the import page). A
  quiz written here unlocks only when it passes the same checks as a repo file. Course 1 keeps its private-repo sync; repo quizzes are
  read-only in the portal (make an editable copy).
- **Record across terms** (*My record*): every course a student took, by term, with released results only (unreleased stay "awaiting
  release"), and an *unofficial* PDF.
- **Branding:** a neutral "Orangebd LMS" header (Admin → Site: name and logo); course logos only inside a course.
- **Marker model** (Admin → AI, admin only): pick a model file that is on the server; the host swaps it within a minute
  (`deploy/model.sh`, cron every minute, writes `LLM_MODEL_FILE` / `LLM_MODEL_ALIAS` into `.env` and recreates only `llm`). The default stays
  Qwen2.5-1.5B-Instruct Q4_K_M in 2.0.0; 2.0.1 switched to Qwen3-1.7B (see [Marking speed and quality](#marking-speed-and-quality-local-ai)).
- **The move to 2.0** (migration 0005) makes the existing course *course 1* in term 2026-27: every row is kept and tagged with course 1,
  every faculty, TA and student role becomes a course-1 membership (student ID and team copied), and course 1 keeps the repo sync, the
  sign-up default and its digest recipients. Tested on a copy of the live database before the release.
- **Rollover** (Admin → New term) now archives the offering as a ZIP, starts the course again in the new term as a new offering, and keeps
  the old one read-only; it no longer deletes anything.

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

**Added in 1.2**

- Sign-up with a gmail.com, orangebd.com or mbstu.ac.bd email (the email is the username), email verification (24 h, one use, 3 emails an hour),
  "Forgot password" by email (60 min). A sign-up whose email matches a roster record links to it; others wait for a teacher's approval.
- One person can hold several roles (admin, faculty, student) and switches portal in the header. A staff member's student record is a
  *staff preview*: it works like a student but is left out of every statistic, export, grade book, at-risk list and digest.
- Course weighting (edit on *Weighting*, must total 100%, audited); every task counts towards a category; overall grade to date and final;
  grade spreadsheet (.xlsx); marks without a portal submission (participation, viva, Demo Day).
- Announcements to everyone or a team, shown on the student dashboard, optionally emailed.
- Daily digest by email during the semester (admin sets dates, time and recipients; default 08:00, Shamim): activity, grading queue,
  students who may need help, quiz statistics and an AI summary.
- Interactive figures (self-hosted `static/charts.js`): students see their weeks against the class median; teachers see trends,
  distributions, per-question difficulty and the at-risk list.
- Local AI (advisory; the teacher stays in control): *AI Assessment* of written answers and submissions against the rubric (per quiz or
  task: "draft, teacher confirms" by default, or "final"), *Explain my mistake* after a practice attempt, AI feedback drafts, practice-question
  drafts for review, a submission similarity check (embeddings), an AI summary in the digest and an at-risk explanation. Every AI result
  stores the model name and every AI score is overridable and audited.

**Admin portal (1.3, `/admin`)**: its own dashboard and navigation for admins (the owner admin is `OWNER_ADMIN_EMAIL`, by default
jahidapon@gmail.com: it can never be demoted, deactivated or deleted, and the last admin can never be removed).
Course name and calendar (weeks, dates, holidays, which weeks students see and when); policies (default attempts, late penalty, upload
size, count and types within the server's 35 MB upload limit, time zone); teams and sections (CSV too); the weighting and its lock;
people (search and filters, roles admin/faculty/TA/student, invitations, activate, password reset by link or one-time password, unlock,
resend verification, sign-up approval, edit, CSV export, read-only "view as student"); sign-up and domains, session timeout, log everyone
out; email status, digest recipients, template previews and a log of sent email; all quizzes by week with bulk lock/unlock and void; AI
switches, draft-only and model status; health, memory, disk, backups (run now, download), audit log with filters and CSV, the job queue
and retries; and the new-semester rollover (a checked, read-only ZIP of the semester, then a clean start). Changing who is an admin, the
rollover, voiding a quiz's attempts and downloading a backup also need the admin's password and a typed confirmation.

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

The first command serves http://localhost:8110 with its own database, Redis, the worker, a mail catcher (every email shows at
http://localhost:8025; nothing leaves the laptop) and the made-up graded quizzes in `tests/fixtures/assessments`
(set `ASSESSMENTS_DIR` to your clone of the private repo to see the real ones). For the AI features, put the two model files in
`~/agentic-se-models` (same files as on the server: `Qwen3-1.7B-Q4_K_M.gguf` from unsloth/Qwen3-1.7B-GGUF and
`nomic-embed-text-v1.5.Q4_K_M.gguf` from nomic-ai/nomic-embed-text-v1.5-GGUF on Hugging Face) and run `docker compose --profile ai up -d`.
The tests fake the model and the mail server. The second runs the tests (auth, permissions,
locks and attempt limits, reseal, reset, grading of every question type, uploads, CSV import, downloads) against a separate test database.
To make a local account: `docker compose exec -T app python -m app.cli create-user --role admin --username me --name "Me"` (prints the username and a first password).

## Marking speed and quality (local AI)

The AI marker is **Qwen3-1.7B Q4_K_M** (unsloth/Qwen3-1.7B-GGUF, sha256 b139949c…1897) with the **compact** prompt in
`app/ai.py` (yes/no per rubric point under a JSON schema, temperature 0, no thinking: `--reasoning-budget 0`), 3 CPU threads,
2 GB cap. **Decision (17 Dec 2026, Jahidul): "Faster Qwen3"**, released as 2.0.1. Admin → AI switches the model back in one change
(the prompt follows the model; Qwen2.5-1.5B goes with the rubric-check prompt). Its file was deleted from the server after Qwen3 was
verified: to switch back, download `qwen2.5-1.5b-instruct-q4_k_m.gguf` (Qwen/Qwen2.5-1.5B-Instruct-GGUF) into `/opt/agentic-se/models` first.

Measured on the production `llm` container after the switch (2.0.1, 17 Dec 2026):

| Run | Time | Marking quality | Memory |
|---|---|---|---|
| Benchmark, 32 labelled answers | **8.1 s per answer** (p90 9.9 s), 0 errors | exact 66%, within 1 point 94%, mean error **0.41** | llm peak 1.51 GiB of 2 GiB |
| Simulated AI Assessment, 60 students × 2 written answers + 6 auto questions (198 steps, real batch code, throwaway database) | **21.2 min**, 0 failed | mean error 0.48 against the labels, 86% within 1 point | llm peak 1,474 MiB; server never below 1.8 GB available; swap 8.07 → 8.28 GB; no OOM, no restart |

The production containers stayed healthy throughout. `bench/simulate_batch.py` and `bench/watch_memory.sh` repeat this run.

The first comparison, which chose the earlier marker, follows. It was run on 17 Dec 2026 by `bench/bench_marking.py` on 32 hand-labelled answers to the Week 1–2 open questions (the labels are in
the private assessments repo, `bench/open-answers.json`), run on the server with the production limits:

| Model / prompt | s per answer | Exact | Within 1 point | Mean error (points) | Peak memory |
|---|---|---|---|---|---|
| Qwen2.5-1.5B Q4_K_M / rubric checks (chosen for 1.3.4–2.0.0) | 17.7 | 53% | 91% | **0.36** | 983 MiB |
| Qwen2.5-1.5B Q4_K_M / compact (yes-no per point, JSON schema) | 7.5 | 38% | 66% | 0.97 | 823 MiB |
| Qwen2.5-1.5B Q3_K_M / compact | 7.4 | 38% | 72% | 0.94 | 1349 MiB |
| Qwen2.5-0.5B Q4_K_M / compact | 4.0 | 38% | 78% | 0.97 | 640 MiB |
| Llama-3.2-1B Q4_K_M / compact | 6.6 | 34% | 59% | 1.22 | 1465 MiB |
| Gemma-3-1B Q4_K_M / compact | 12.4 | 28% | 84% | 0.91 | 1099 MiB |
| Qwen3-1.7B Q4_K_M / compact (**chosen in 2.0.1**) | 10.6 | 66% | 81% | 0.56 | 1884 MiB |
| Qwen3-1.7B Q4_K_M / evidence quotes per point | 18.6 | 69% | 84% | 0.47 | 1441 MiB |
| Qwen3-1.7B Q4_K_M / compact, 4 threads | 13.9 | 62% | 88% | 0.50 | 1140 MiB |
| Qwen2.5-1.5B Q4_K_M / evidence quotes per point | 16.5 | 34% | 81% | 0.94 | 1901 MiB |
| Qwen2.5-1.5B Q4_K_M / short reason per point | 14.0 | 47% | 62% | 1.03 | 830 MiB |
| Qwen2.5-0.5B Q4_K_M / evidence quotes per point | 8.4 | 31% | 62% | 1.22 | 649 MiB |

No CPU-only option reached the 5 s per answer target with marking close to the chosen one: the only model near it (0.5B) makes
almost three times the error. Speed comes instead from the batch design: written answers are grouped by question (the server reuses
the cached question and rubric), feedback on auto-marked questions is written once per distinct wrong answer and reused, and each
student's summary is built from the marks without a model call. Teacher review before release stays mandatory.

## Email (Gmail App Password)

Email goes out through Gmail SMTP as `jahidapon@gmail.com`. It needs a Gmail **App Password** (Google Account → Security → 2-Step Verification →
App passwords). Only the account owner creates it and types it in. On a Mac with the server's SSH login, run this one command; it asks for
the password without showing it, writes it into `/opt/agentic-se/.env` (mode 600) and restarts only the app and its worker:

```bash
ssh -t root@62.171.148.12 'read -rsp "Gmail App Password for jahidapon@gmail.com: " P; echo; P=$(printf %s "$P" | tr -d " "); sed -i "/^SMTP_USER=/d;/^SMTP_PASSWORD=/d" /opt/agentic-se/.env; printf "SMTP_USER=jahidapon@gmail.com\nSMTP_PASSWORD=%s\n" "$P" >> /opt/agentic-se/.env; chmod 600 /opt/agentic-se/.env; unset P; cd /opt/agentic-se && docker compose up -d app worker'
```

Then, on the Admin settings page, press **Send a test email to me**. Until the password is set, sign-up, email reset, announcement emails and
the digest show "email not configured" and the rest of the portal works as before. `MAIL_ALLOWLIST` in `.env` limits email to the listed
addresses while testing. The digest goes out only between the semester dates set on the Admin settings page.

## Content updates

- **Graded quizzes and practice sets 2–3** (private): commit them to `agentic-se-assessments`, then run `tools/sync_assessments.sh` from this repo.
  It checks them, copies them with rsync over SSH to `/opt/agentic-se/assessments` (mode 700) and imports them. No image rebuild.
- **Practice set 1** (public): change `weeks/week-NN/practice/set-1.json`, run `python3 tools/check_quiz.py`, then build and deploy a new
  image (it carries the practice sets): see [Release](#release). The app syncs content when it starts.

The app reads graded quizzes and practice sets 2–3 only from `ASSESSMENTS_DIR` (`/assessments` in the container) and ignores them among the public files.
A sync never changes lock state, attempt limits or attempts. New quizzes arrive locked. Each attempt keeps a copy of the questions it was
answered against, so editing a quiz later never changes old scores. An admin can also press **Sync content now** on the Admin page.

## Release

Every deployable change gets a new semver tag plus `latest`, built for amd64 and arm64 and pushed to Docker Hub. The server runs exactly that
published tag (`LMS_VERSION` in `.env`), never a local build. Add a row to the Releases table in [README.md](README.md).
Third-party images (Postgres, Redis, llama.cpp) are official images pinned by version and digest in the compose files.

### Release history

The five newest releases are in [README.md](README.md#releases). Older ones:

| Tag | Date | What changed |
|---|---|---|
| 2.0.0 | 2026-12-17 | Many courses and terms, one account with a role per course, bulk setup from a spreadsheet with a dry run, faculty course setup, quiz authoring and import, record across terms, marker model setting |
| 1.3.4 | 2026-12-17 | Faster AI Assessment: feedback once per distinct wrong answer, summaries from the marks; marker benchmark |
| 1.3.3 | 2026-12-17 | Release waits until written answers are marked; mark fields accept any decimal; plain-text email fixed |
| 1.3.2 | 2026-12-17 | AI feedback no longer cut short on long quizzes; "Quick" AI Assessment (written answers only) |
| 1.3.1 | 2026-12-17 | Graded results only after the teacher releases them; one-click AI Assessment with review before release; worker without forking |
| 1.3.0 | 2026-12-17 | Admin portal: course setup, people, access, email, content, AI and system pages; semester rollover |
| 1.2.0 | 2026-12-17 | Sign-up by email, several roles, weighting and .xlsx grades, announcements, daily digest, figures, local AI |
| 1.1.1 | 2026-12-17 | Practice sets 2–3 private, like graded quizzes |
| 1.1.0 | 2026-12-17 | Graded quizzes read only from the private assessments folder |
| 1.0.0 | 2026-12-17 | First release: both portals, quizzes, tasks, grading, downloads |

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
| `status.sh`, `status_collect.py`, `status/` | about every 10 seconds (cron, see `deploy/cron.d-agentic-se`), writes the LMS's own containers' state, the host totals and the model files for Admin → System, Live grid and AI (read-only mount) |
| `model.sh`, `model.log` | every minute: if an admin switched the marker model on Admin → AI, sets it in `.env` and recreates only `llm` |
| `archives/` | semester archives made by the rollover (read-only ZIPs) |
| `initial-credentials.txt` | the first teacher passwords (chmod 600); delete it once both teachers have logged in |

Containers (all with memory caps): `app` (384 MB), `worker` (256 MB; runs jobs one at a time and the digest schedule), `db` (256 MB),
`redis` (64 MB; queue and cache), `llm` (2 GB; llama.cpp with Qwen3-1.7B Q4_K_M, 3 CPUs, no thinking) and `embed` (512 MB; nomic-embed-text-v1.5).
Both model servers use the `llama.cpp:server` image already on the server and unload their model after 5 idle minutes
(`--sleep-idle-seconds 300`). Model files live in `/opt/agentic-se/models`. The production Ollama on the host is not used.

The app listens on 127.0.0.1:8110; host nginx serves `orange-lms.62-171-148-12.sslip.io` with a Let's Encrypt certificate
(site file in [deploy/](deploy/nginx-orange-lms.conf), TLS added by `certbot --nginx`). Memory limits: app 384 MB, database 256 MB.
The address was `agentic-se.62-171-148-12.sslip.io` until 18 December 2026; that host keeps its certificate and answers every
request with a 301 to the same path on the new host, so old links and bookmarks still work. Links in emails use `SITE_URL`.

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
