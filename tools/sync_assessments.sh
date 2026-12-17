#!/usr/bin/env bash
# Publish the PRIVATE graded quizzes to the course LMS. Run on an instructor's machine (macOS or Linux).
#
#   tools/sync_assessments.sh
#
# 1. clones or pulls the private repo thinking-automata/agentic-se-assessments into $ASSESSMENTS_DIR
#    (default ~/agentic-se-assessments; it must be outside this public repo)
# 2. checks every weeks/week-NN/quiz.json and practice/set-2.json, set-3.json with tools/check_quiz.py (stops on any error)
# 3. copies weeks/ with rsync over SSH into the server's private folder /opt/agentic-se/assessments (mode 700)
# 4. runs the LMS import: new quizzes arrive LOCKED; lock state and attempts are never changed
#
# Needs: read access to the private repo (gh or git), and the existing root SSH login to the server.
# It creates no keys or tokens. Only committed, pushed quiz files are published.
set -euo pipefail

REPO=thinking-automata/agentic-se-assessments
DIR=${ASSESSMENTS_DIR:-$HOME/agentic-se-assessments}
SERVER=${LMS_SERVER:-root@62.171.148.12}
REMOTE=/opt/agentic-se/assessments
ROOT=$(cd "$(dirname "$0")/.." && pwd)

case "$(cd "$(dirname "$DIR")" 2>/dev/null && pwd)/" in
  "$ROOT"/*) echo "Keep the private repo outside the public repo (ASSESSMENTS_DIR=$DIR)." >&2; exit 1 ;;
esac

if [ -d "$DIR/.git" ]; then
  if [ -n "$(git -C "$DIR" status --porcelain)" ]; then
    echo "$DIR has uncommitted changes. Commit and push them first: only reviewed, pushed quizzes go live." >&2
    exit 1
  fi
  git -C "$DIR" pull --ff-only --quiet
else
  if command -v gh >/dev/null; then gh repo clone "$REPO" "$DIR" -- --quiet
  else git clone --quiet "https://github.com/$REPO.git" "$DIR"; fi
fi
echo "Private repo at $DIR, commit $(git -C "$DIR" rev-parse --short HEAD)"

FILES=()
while IFS= read -r f; do FILES+=("$f"); done < <(find "$DIR/weeks" \( -path '*/week-[0-9][0-9]/quiz.json' -o -path '*/week-[0-9][0-9]/practice/set-[23].json' \) | sort)
[ ${#FILES[@]} -gt 0 ] || { echo "No weeks/week-NN/quiz.json found in $DIR." >&2; exit 1; }
python3 "$ROOT/tools/check_quiz.py" "${FILES[@]}"

# rsync only the weeks/ folder; the server folder is owned by the app's user (uid 10001) and closed to everyone else
ssh "$SERVER" "install -d -m 700 $REMOTE"
rsync -rlt --delete --exclude '.git' --exclude '.DS_Store' "$DIR/weeks" "$SERVER:$REMOTE/"
ssh "$SERVER" "chown -R 10001:10001 $REMOTE && chmod -R go-rwx $REMOTE && chmod 700 $REMOTE \
  && cd /opt/agentic-se && docker compose exec -T app python -m app.cli sync"
echo "Done. New quizzes are locked: unlock them in the LMS (Teacher → Quizzes) when the class is ready."
