#!/usr/bin/env bash
# Week 2 setup check for macOS and Linux.
# Checks Git (from Week 1), the GitHub CLI (gh), gh login, the "project" scope,
# and that the Track 2 local model (Ollama + qwen2.5-coder) answers.
# It only reads; it changes nothing and downloads nothing.
#
# To test a different local model, set W2_MODEL, for example:
#   W2_MODEL=qwen2.5-coder:7b bash weeks/week-02/stream-b/scripts/check-setup.sh
# Ollama address: $OLLAMA_HOST_URL, else $OLLAMA_API_BASE (set inside the course image),
# else http://127.0.0.1:11434.
#
# Run from the repository root:
#   bash weeks/week-02/stream-b/scripts/check-setup.sh

set -u

PASS=0
FAIL=0
WARN=0

ok()   { printf '  [ OK ]  %s\n' "$1"; PASS=$((PASS + 1)); }
bad()  { printf '  [FAIL]  %s\n' "$1"; printf '          Fix: %s\n' "$2"; FAIL=$((FAIL + 1)); }
warn() { printf '  [WARN]  %s\n' "$1"; printf '          Fix: %s\n' "$2"; WARN=$((WARN + 1)); }

# version_ge A B: true if version A >= version B (numbers only, like 2.40.0)
version_ge() {
  [ "$(printf '%s\n%s\n' "$2" "$1" | sort -t. -k1,1n -k2,2n -k3,3n | head -n1)" = "$2" ]
}

echo "Week 2 setup check ($(uname -s))"
echo

# 1. Git
if command -v git >/dev/null 2>&1; then
  ok "Git found: $(git --version)"
  if [ -n "$(git config --global user.name 2>/dev/null)" ] && [ -n "$(git config --global user.email 2>/dev/null)" ]; then
    ok "Git user.name and user.email are set"
  else
    bad "Git user.name or user.email is not set" "git config --global user.name \"Your Name\" (see Week 1 setup)"
  fi
else
  bad "Git not found" "install Git (see the Week 1 setup guide)"
fi

# 2. GitHub CLI
MIN_GH="2.40.0"
if command -v gh >/dev/null 2>&1; then
  GH_VERSION="$(gh --version | head -n1 | sed -E 's/^gh version ([0-9.]+).*/\1/')"
  if version_ge "$GH_VERSION" "$MIN_GH"; then
    ok "GitHub CLI found: gh $GH_VERSION"
  else
    bad "gh $GH_VERSION is older than $MIN_GH" "upgrade gh (see the setup guide for your OS)"
  fi

  # 3. Logged in?
  AUTH_OUT="$(gh auth status 2>&1)"
  if gh auth status >/dev/null 2>&1; then
    ACCOUNT="$(printf '%s\n' "$AUTH_OUT" | sed -n -E 's/.*Logged in to ([^ ]+) account ([^ ]+).*/\2 on \1/p' | head -n1)"
    ok "gh is logged in${ACCOUNT:+: $ACCOUNT}"

    # 4. project scope (needed for GitHub Projects)
    SCOPES="$(printf '%s\n' "$AUTH_OUT" | grep -i 'Token scopes' | head -n1)"
    if printf '%s\n' "$SCOPES" | grep -Eq "'project'"; then
      ok "Token has the 'project' scope"
    elif [ -z "$SCOPES" ]; then
      warn "Could not read token scopes" "run: gh auth status   and look for 'project' in Token scopes"
    else
      bad "Token is missing the 'project' scope" "gh auth refresh -s project"
    fi
  else
    bad "gh is not logged in" "gh auth login"
  fi
else
  bad "GitHub CLI (gh) not found" "install gh (see the setup guide for your OS)"
fi

# 5. Python (used by affinity.py)
PY=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1; then PY="$candidate"; break; fi
done
if [ -n "$PY" ] && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
  ok "Python found: $("$PY" --version 2>&1)"
elif [ -n "$PY" ]; then
  warn "Python is older than 3.10: $("$PY" --version 2>&1)" "install Python 3.10+ (see Week 1 setup)"
else
  bad "Python not found" "install Python 3.10+ (see Week 1 setup)"
fi

# 6. VS Code command line (optional)
if [ -n "${COURSE_DIR:-}" ]; then
  : # inside the course image: VS Code runs on the laptop, not in the container
elif command -v code >/dev/null 2>&1; then
  ok "VS Code 'code' command found"
else
  warn "VS Code 'code' command not on PATH (optional)" "in VS Code: Command Palette > Shell Command: Install 'code' command in PATH"
fi

# 7. Track 2 local model (from Week 1). Problems here are warnings, not failures.
# Natively Ollama is on this computer; inside the course image OLLAMA_API_BASE points to the host.
OLLAMA_URL="${OLLAMA_HOST_URL:-${OLLAMA_API_BASE:-http://127.0.0.1:11434}}"
if ! command -v curl >/dev/null 2>&1; then
  warn "curl not found, so the local model was not tested" "install curl (Ubuntu/Debian: sudo apt install curl)"
elif ! curl -s -m 5 "$OLLAMA_URL/api/version" >/dev/null 2>&1; then
  if [ -z "${OLLAMA_API_BASE:-}" ] && ! command -v ollama >/dev/null 2>&1; then
    warn "Ollama not found (Track 2, Week 1)" "finish the Week 1 Track 2 setup (docs/agentic-toolchain.md)"
  else
    warn "Ollama is not reachable at $OLLAMA_URL" "start Ollama on your computer (the app, or: ollama serve)"
  fi
else
  TAGS="$(curl -s -m 10 "$OLLAMA_URL/api/tags")"
  MODEL="${W2_MODEL:-$(printf '%s' "$TAGS" | grep -o '"name":"qwen2\.5-coder[^"]*"' | head -n1 | sed 's/"name":"//; s/"$//')}"
  if [ -z "$MODEL" ]; then
    warn "No qwen2.5-coder model in Ollama" "finish Week 1 Track 2: ollama pull qwen2.5-coder:3b (1.9 GB, use Wi-Fi)"
  elif ! printf '%s' "$TAGS" | grep -q "\"name\":\"$MODEL\""; then
    warn "Model $MODEL is not in Ollama" "run: ollama list   and pick a model you have"
  else
    echo "  ....    asking $MODEL for a one-word answer (the first load can take a minute)"
    REPLY="$(curl -s -m 180 "$OLLAMA_URL/api/generate" \
      -d "{\"model\":\"$MODEL\",\"prompt\":\"Reply with the single word OK.\",\"stream\":false,\"options\":{\"num_predict\":5}}" 2>/dev/null)"
    ANSWER="$(printf '%s' "$REPLY" | sed -n 's/.*"response":"\([^"]*\)".*/\1/p' | tr -d '\n' | cut -c1-40)"
    if [ -n "$ANSWER" ]; then
      ok "Local model $MODEL answered: $ANSWER"
    else
      warn "Local model $MODEL did not answer" "run: ollama run $MODEL \"Say OK\"   and read the error"
    fi
  fi
fi

echo
echo "Result: $PASS OK, $WARN warning(s), $FAIL failed"
if [ "$FAIL" -gt 0 ]; then
  echo "Fix the FAIL items, then run this check again."
  exit 1
fi
echo "You are ready for the Week 2 lab."
exit 0
