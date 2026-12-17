#!/bin/sh
# Switches the AI marker model when an admin asked for it on Admin > AI (cron: every minute, /etc/cron.d/agentic-se).
# The app writes backups/.model-requested ({"file": ..., "alias": ...}); this script checks the file exists in models/,
# writes LLM_MODEL_FILE and LLM_MODEL_ALIAS into .env and recreates only the llm container of this project.
set -eu
DIR=/opt/agentic-se
REQ=$DIR/backups/.model-requested
[ -f "$REQ" ] || exit 0
cd "$DIR"
FILE=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["file"])' "$REQ" 2>/dev/null || true)
ALIAS=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["alias"])' "$REQ" 2>/dev/null || true)
rm -f "$REQ"
if ! printf '%s' "$FILE" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.gguf$' || [ ! -f "models/$FILE" ] \
   || ! printf '%s' "$ALIAS" | grep -Eq '^[a-z0-9][a-z0-9._-]{0,59}$'; then
  echo "$(date -Is) model switch refused: '$FILE' '$ALIAS'" >> "$DIR/model.log"
  exit 0
fi
grep -v '^LLM_MODEL_FILE=\|^LLM_MODEL_ALIAS=' .env > .env.tmp
printf 'LLM_MODEL_FILE=%s\nLLM_MODEL_ALIAS=%s\n' "$FILE" "$ALIAS" >> .env.tmp
chmod 600 .env.tmp
mv .env.tmp .env
docker compose up -d llm >> "$DIR/model.log" 2>&1
echo "$(date -Is) marker model is now $FILE ($ALIAS)" >> "$DIR/model.log"
