#!/bin/sh
# Writes the state of the LMS's own containers (project agentic-se only) for Admin → System.
# Read-only: it lists and measures, it never starts, stops or changes anything. Run by cron every 5 minutes.
set -eu
OUT=/opt/agentic-se/status/status.json
mkdir -p /opt/agentic-se/status
cd /opt/agentic-se
IDS=$(docker compose ps -q)
[ -n "$IDS" ] || exit 0
docker stats --no-stream --format '{{json .}}' $IDS > /opt/agentic-se/status/.stats
docker inspect --format '{{json .}}' $IDS | python3 -c '
import json, sys, datetime
stats = {}
for line in open("/opt/agentic-se/status/.stats"):
    d = json.loads(line); stats[d["Name"]] = d
out = []
for line in sys.stdin:
    c = json.loads(line); name = c["Name"].lstrip("/"); s = stats.get(name, {})
    h = (c["State"].get("Health") or {}).get("Status")
    out.append({"name": name, "state": c["State"]["Status"] + (" (" + h + ")" if h else ""), "mem": s.get("MemUsage", ""), "cpu": s.get("CPUPerc", "")})
import os
models = []
for f in sorted(os.listdir("/opt/agentic-se/models")) if os.path.isdir("/opt/agentic-se/models") else []:
    if f.endswith(".gguf"):
        models.append({"file": f, "size": "%.1f GB" % (os.path.getsize(os.path.join("/opt/agentic-se/models", f)) / 1e9)})
json.dump({"at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "containers": sorted(out, key=lambda x: x["name"]), "models": models}, open("'"$OUT"'.tmp", "w"))
'
mv "$OUT.tmp" "$OUT"
chmod 644 "$OUT"
