#!/usr/bin/env bash
# Week 1 setup check for macOS and Linux.
#
# Usage:
#   bash check-setup.sh
#   bash check-setup.sh | tee my-setup-check.txt
#
# It prints the version of each tool, PASS or FAIL against the course
# minimum, and your Git identity. It changes nothing on your computer.
# Exit code: 0 if every required check passes, 1 otherwise.

set -u

FAILS=0
WARNS=0

# version_ge A B: true if version A >= version B (numeric, dot separated).
version_ge() {
  local a b i
  IFS=. read -r -a a <<< "$1"
  IFS=. read -r -a b <<< "$2"
  for i in 0 1 2; do
    local x="${a[$i]:-0}" y="${b[$i]:-0}"
    x="${x//[!0-9]/}"; y="${y//[!0-9]/}"
    x="${x:-0}"; y="${y:-0}"
    if (( 10#$x > 10#$y )); then return 0; fi
    if (( 10#$x < 10#$y )); then return 1; fi
  done
  return 0
}

# first_version "text": print the first x.y or x.y.z number found in text.
first_version() {
  local re='([0-9]+\.[0-9]+(\.[0-9]+)?)'
  if [[ "$1" =~ $re ]]; then
    printf '%s\n' "${BASH_REMATCH[1]}"
  fi
}

line() { printf '%-6s %-16s %-12s %s\n' "$1" "$2" "$3" "$4"; }

# check NAME COMMAND MINIMUM REQUIRED(yes/no) HINT
check() {
  local name="$1" cmd="$2" min="$3" required="$4" hint="$5"
  local bin="${cmd%% *}"
  if ! command -v "$bin" > /dev/null 2>&1; then
    if [ "$required" = yes ]; then
      line FAIL "$name" "missing" "need $min or newer. $hint"
      FAILS=$((FAILS + 1))
    else
      line WARN "$name" "missing" "optional now. $hint"
      WARNS=$((WARNS + 1))
    fi
    return
  fi
  local out ver
  out="$($cmd 2>&1 | head -n 1)"
  ver="$(first_version "$out")"
  if [ -z "$ver" ]; then
    line WARN "$name" "unknown" "could not read version from: $out"
    WARNS=$((WARNS + 1))
  elif version_ge "$ver" "$min"; then
    line PASS "$name" "$ver" "minimum $min"
  elif [ "$required" = yes ]; then
    line FAIL "$name" "$ver" "too old, need $min or newer. $hint"
    FAILS=$((FAILS + 1))
  else
    line WARN "$name" "$ver" "older than $min. $hint"
    WARNS=$((WARNS + 1))
  fi
}

echo "Week 1 setup check"
echo "Date:     $(date '+%Y-%m-%d %H:%M')"
echo "System:   $(uname -s) $(uname -r) ($(uname -m))"
if [ -r /etc/os-release ]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  echo "Distro:   ${PRETTY_NAME:-unknown}"
elif command -v sw_vers > /dev/null 2>&1; then
  echo "macOS:    $(sw_vers -productVersion)"
fi
echo

echo "Tools"
line RESULT TOOL VERSION NOTE
check "git"     "git --version"     "2.28"  yes "See the setup guide for your system."
check "python3" "python3 --version" "3.10"  yes "Install Python 3.10 or newer."
check "node"    "node --version"    "20.0"  yes "Install the Node.js LTS release."
check "npm"     "npm --version"     "9.0"   yes "npm comes with Node.js."
check "code"    "code --version"    "1.80"  no  "Install VS Code and add the 'code' command to PATH."
check "gh"      "gh --version"      "2.0"   no  "GitHub CLI is needed from Week 2."
echo

echo "Git settings"
if command -v git > /dev/null 2>&1; then
  for key in user.name user.email; do
    val="$(git config --global --get "$key" 2>/dev/null || true)"
    if [ -n "$val" ]; then
      line PASS "$key" "set" "$val"
    else
      line FAIL "$key" "not set" "run: git config --global $key \"...\""
      FAILS=$((FAILS + 1))
    fi
  done
  val="$(git config --global --get init.defaultBranch 2>/dev/null || true)"
  if [ "$val" = main ]; then
    line PASS "defaultBranch" "main" ""
  else
    line WARN "defaultBranch" "${val:-not set}" "run: git config --global init.defaultBranch main"
    WARNS=$((WARNS + 1))
  fi
else
  line FAIL "git config" "-" "install Git first"
  FAILS=$((FAILS + 1))
fi
echo

if [ "$FAILS" -eq 0 ]; then
  echo "RESULT: PASS ($WARNS warning(s)). Your computer is ready for Week 1."
  exit 0
else
  echo "RESULT: FAIL ($FAILS failed, $WARNS warning(s)). Fix the FAIL lines, then run this again."
  exit 1
fi
