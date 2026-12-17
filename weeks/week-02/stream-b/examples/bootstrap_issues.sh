#!/usr/bin/env bash
# Create the sample labels and issues in YOUR team repository with the GitHub CLI.
#
# Usage:
#   ./bootstrap_issues.sh --repo OWNER/REPO --dry-run      # print the commands only (try this first)
#   ./bootstrap_issues.sh --repo OWNER/REPO                # create labels and issues
#   ./bootstrap_issues.sh --repo OWNER/REPO --labels-only  # create labels, no issues
#   ./bootstrap_issues.sh --repo OWNER/REPO --project "Team 0 board"
#                                                          # also add each issue to a project (by title)
#
# Reads labels.tsv and sample-issues.tsv from the same folder as this script.
# Needs: gh installed and logged in (gh auth status). --project needs the
# "project" scope: gh auth refresh -s project
# Works on macOS, Linux and Git Bash on Windows (bash 3.2 or newer).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LABELS_FILE="$SCRIPT_DIR/labels.tsv"
ISSUES_FILE="$SCRIPT_DIR/sample-issues.tsv"

REPO=""
PROJECT=""
DRY_RUN=0
LABELS_ONLY=0

usage() {
  sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'
  exit "${1:-0}"
}

while [ $# -gt 0 ]; do
  case "$1" in
    --repo)        REPO="${2:-}"; shift 2 ;;
    --project)     PROJECT="${2:-}"; shift 2 ;;
    --dry-run)     DRY_RUN=1; shift ;;
    --labels-only) LABELS_ONLY=1; shift ;;
    -h|--help)     usage 0 ;;
    *) echo "Unknown option: $1" >&2; usage 1 ;;
  esac
done

if [ -z "$REPO" ]; then
  echo "Error: --repo OWNER/REPO is required (for example --repo my-team/licence-renewal)." >&2
  exit 1
fi
case "$REPO" in
  */*) ;;
  *) echo "Error: --repo must look like OWNER/REPO, got '$REPO'." >&2; exit 1 ;;
esac

# run: print the command; run it unless --dry-run.
run() {
  printf '+'
  printf ' %q' "$@"
  printf '\n'
  if [ "$DRY_RUN" -eq 0 ]; then
    "$@"
  fi
}

if [ "$DRY_RUN" -eq 0 ]; then
  if ! command -v gh >/dev/null 2>&1; then
    echo "Error: gh is not installed. See the Week 2 setup guide." >&2
    exit 1
  fi
  if ! gh auth status >/dev/null 2>&1; then
    echo "Error: gh is not logged in. Run: gh auth login" >&2
    exit 1
  fi
else
  echo "# DRY RUN: nothing will be sent to GitHub."
fi

echo "# Labels for $REPO"
label_count=0
while IFS=$'\t' read -r name color description || [ -n "$name" ]; do
  case "$name" in ''|'#'*) continue ;; esac
  run gh label create "$name" --repo "$REPO" --color "$color" --description "$description" --force
  label_count=$((label_count + 1))
done < "$LABELS_FILE"

issue_count=0
if [ "$LABELS_ONLY" -eq 0 ]; then
  echo "# Issues for $REPO"
  while IFS=$'\t' read -r title labels body || [ -n "$title" ]; do
    case "$title" in ''|'#'*) continue ;; esac
    body_text="$(printf '%b' "$body")"
    body_text="$body_text

_Sample issue created by bootstrap_issues.sh (Week 2, fictional example)._"
    if [ -n "$PROJECT" ]; then
      run gh issue create --repo "$REPO" --title "$title" --label "$labels" --body "$body_text" --project "$PROJECT"
    else
      run gh issue create --repo "$REPO" --title "$title" --label "$labels" --body "$body_text"
    fi
    issue_count=$((issue_count + 1))
  done < "$ISSUES_FILE"
fi

if [ "$DRY_RUN" -eq 1 ]; then
  echo "# Done (dry run): $label_count labels and $issue_count issues would be created."
else
  echo "# Done: $label_count labels and $issue_count issues created in $REPO."
fi
