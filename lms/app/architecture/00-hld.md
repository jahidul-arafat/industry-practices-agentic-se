# High-level design (HLD)

The Orangebd LMS is one Python web application (FastAPI with server-rendered Jinja pages) and one background worker built from
the same Docker image, with PostgreSQL, Redis and two local llama.cpp model servers. Everything runs as the Docker Compose
project `agentic-se` on one CPU-only server, behind the host's nginx. There is no GPU and no paid AI service.

## Components

| Component | What it is | What it does |
|---|---|---|
| Browser | Students, teaching assistants, faculty, administrators | Server-rendered pages; small static scripts only (strict Content-Security-Policy, no inline scripts) |
| nginx (host) | Host reverse proxy, Let's Encrypt TLS (`certbot --nginx`) | `orange-lms.62-171-148-12.sslip.io` → `127.0.0.1:8110`; the old `agentic-se` host answers 301 to the same path |
| app | FastAPI + Jinja2, Uvicorn, image `jahidularafat/agentic-se-lms:<tag>` (384 MB cap) | Every page and form; authentication, roles and course scope; the built-in assistant engine; the AI gateway; the demo environment |
| worker | Same image, `worker` command (RQ; 256 MB cap) | Background jobs one at a time: AI marking and drafts, e-mail, the daily digest, reminders, the expired-attempt sweep |
| PostgreSQL 17 | `db` (256 MB cap, 30 connections) | All records; Alembic migrations run on app start |
| Redis 7 | `redis` (64 MB cap, append-only) | The job queue (RQ), request counters, short caches |
| llm | llama.cpp server with Qwen (2 GB cap, 3 CPUs) | The institution's own model: AI Assessment of written answers, draft feedback, practice drafts; unloads after 5 idle minutes |
| embed | llama.cpp server with nomic-embed-text (512 MB cap) | Text embeddings for the similarity check |
| Mail | Gmail SMTP (production), Mailpit (laptop), the in-app demo inbox | Verification, password reset, invitations, reminders, the digest; demo accounts' mail is captured, never sent |
| AI gateway → OpenRouter | `app/assist/` | Optional personal AI (each user's own key, strict $0, the orchestrator picks free models); outbound HTTPS guarded |
| Backups | Host cron `backup.sh` | Nightly `pg_dump` (7 days kept) and on an admin's request; each release also takes one before deploying |
| Model manager | Host cron `model.sh` | Downloads or switches the local model files when an administrator asks (Admin › AI) |
| Collector | Host cron `status.sh` + `status_collect.py` (about every 10 s) | Measures only this LMS's containers and the host totals; writes a JSON file the app reads (read-only mount) |
| Images | Docker Hub `jahidularafat/agentic-se-lms` | Multi-arch images; the server runs only published tags |
| Course site | GitHub Pages (`docs/`) | Public course pages exported by `tools/build_site.sh` |
| Assessments | Private repository synced to `/opt/agentic-se/assessments` (read-only mount) | Graded quizzes and answer keys; never in the public repository or the image |

## Trust boundaries and data classes

1. **Internet → nginx**: TLS only; nginx passes the request to the app on the loopback interface.
2. **nginx → app**: the app authenticates every request (signed session cookie, CSRF token on every form) and decides by
   role and course scope; past-term courses are read-only.
3. **app/worker → database, Redis, models**: an internal Docker network; nothing is published except the app on 127.0.0.1.
4. **app → outside**: only two kinds of outbound traffic: e-mail to Gmail SMTP, and (personal AI) HTTPS to OpenRouter or an
   administrator-approved endpoint, through the SSRF guard (public addresses only, port 443, redirects re-checked).
5. **Host → app**: the collector writes a JSON file; the app reads it through a read-only mount. The app never sees the Docker
   socket.

| Data class | Where | Leaves the server? |
|---|---|---|
| Marks, submissions, attempts, reflections, peer feedback, staff notes | PostgreSQL | No (except a grading suggestion where a course explicitly allows an outside provider; off by default) |
| Personal AI keys | PostgreSQL, Fernet-encrypted with `AI_KEY_KEK` (server `.env` only) | Only to the owner's own provider, for the owner's request |
| Course material (published weeks) | Image `/content`, course settings | Short excerpts to a user's own provider when they ask |
| Graded quizzes, answer keys | Private assessments folder | No |
| Uploaded files (submissions, materials) | `/opt/agentic-se/uploads` | No |
| Archived semesters (read-only ZIPs) | `/opt/agentic-se/archives` | No |
| Database backups | `/opt/agentic-se/backups` (host folder, readable by the app for an administrator's download) | No |
| E-mail addresses | PostgreSQL | To Gmail SMTP for real accounts; demo accounts never |
| Telemetry | Collector JSON, Redis counters | No; no names of other services, no user data |

## Queueing: why Redis and RQ, and when to change

The job and notification rows in PostgreSQL (`notifications`, `ai_jobs`, `email_log`) are the record. Redis and RQ only carry
"do job N" after the transaction commits, so a lost queue message loses no notification: the row is still there to resend.

| Option | Fits when | Here |
|---|---|---|
| Redis + RQ (now) | one server, hundreds of jobs a day, work-queue pattern | already running for cache and counters; 64 MB cap |
| PostgreSQL `SKIP LOCKED` queue, or Redis Streams | jobs must survive a worker restart with heartbeats and retries | the next step if interrupted jobs recur; no new service |
| RabbitMQ | many queues, acknowledgements, dead-letter queues, priorities | not needed at one course and one worker |
| Kafka / Redpanda with an outbox table | several services consume the same events, replay, very high volume | a cluster and gigabytes of memory for a few hundred messages a day |
