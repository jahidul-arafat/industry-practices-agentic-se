#!/bin/sh
# Writes the state of the LMS's own containers (project agentic-se only) for Admin -> System and Admin -> Live system grid.
# Read-only: it lists and measures, it never starts, stops or changes anything. No container ever gets the Docker socket:
# this runs on the host and writes a JSON file the app reads through a read-only mount (/host/status).
# 2.6: cron runs it about every 10 seconds; numeric CPU and memory, uptime and health per container (agentic-se-* only),
# one anonymous host total (load, memory, disk; no other service is named) and nginx's state. Logic: status_collect.py.
set -eu
DIR=/opt/agentic-se
OUT=$DIR/status/status.json
mkdir -p "$DIR/status"
cd "$DIR"
IDS=$(docker compose ps -q)
[ -n "$IDS" ] || exit 0
docker stats --no-stream --format '{{json .}}' $IDS > "$DIR/status/.stats"
NGINX=$(systemctl is-active nginx 2>/dev/null || true)
docker inspect --format '{{json .}}' $IDS | NGINX="$NGINX" python3 "$DIR/status_collect.py" "$DIR/status/.stats" "$OUT"
