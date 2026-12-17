#!/bin/sh
# Nightly backup of the LMS database (cron: /etc/cron.d/agentic-se). Keeps 7 days.
# Also logs the size of the uploads folder and the free disk, and warns when the disk is over 95%.
set -eu
DIR=/opt/agentic-se
OUT=$DIR/backups
mkdir -p "$OUT"
chmod 700 "$OUT"
STAMP=$(date +%Y-%m-%d_%H%M)
cd "$DIR"
docker compose exec -T db pg_dump -U lms -d lms --format=custom > "$OUT/lms-$STAMP.dump.tmp"
mv "$OUT/lms-$STAMP.dump.tmp" "$OUT/lms-$STAMP.dump"
chmod 600 "$OUT/lms-$STAMP.dump"
# the app (uid 10001) lists backups and lets an admin download the latest (password + typed confirmation, audited)
chown 10001:10001 "$OUT" "$OUT/lms-$STAMP.dump"
find "$OUT" -name 'lms-*.dump' -mtime +6 -delete
UPLOADS=$(du -sh "$DIR/uploads" | cut -f1)
DUMP=$(du -sh "$OUT/lms-$STAMP.dump" | cut -f1)
USE=$(df --output=pcent / | tail -1 | tr -dc 0-9)
echo "$(date -Is) backup lms-$STAMP.dump ($DUMP), uploads $UPLOADS, disk ${USE}% used" >> "$DIR/backup.log"
if [ "$USE" -ge 95 ]; then echo "$(date -Is) WARNING: disk ${USE}% used" >> "$DIR/backup.log"; fi
