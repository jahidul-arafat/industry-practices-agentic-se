# LLD: release, deploy, backup and telemetry

**Build**: tests in Docker → commit on `main` (no AI trailer) → multi-arch image pushed to Docker Hub with a semantic tag
(`docker buildx … --push`). The server runs only published tags (`LMS_VERSION` in `/opt/agentic-se/.env`).

**Deploy script** (`/root/deployXYZ.sh`): baseline of course 1 → `pg_dump` backup (stops if empty) and copies of `.env` and the
compose file → switch the tag → recreate only app and worker → wait for health, else roll back the image → `nginx -t` (test
only) → migration level → course-1 diff → public `/healthz`. Migrations are tested first on a copy of the live database.

**Backups**: nightly at 02:30 (7 days kept), on an admin's request, and before every deploy; in `/opt/agentic-se/backups`,
a host folder the app can read so an administrator can download a backup (password and typed confirmation required).

**Telemetry**: `/etc/cron.d/agentic-se` (in the repository as `deploy/cron.d-agentic-se`) runs `status.sh` five times a minute
(every 10 s, under `flock` so runs never overlap); `status.sh` calls `status_collect.py` (both installed in `/opt/agentic-se`): `docker stats`/`docker inspect` for this project's
containers only (`docker compose ps -q`), plus host totals (load, memory, disk) and nginx's state; it writes
`/opt/agentic-se/status/status.json`, mounted read-only at `/host/status`. The Docker socket is never mounted into a container.
