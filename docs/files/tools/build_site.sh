#!/usr/bin/env bash
# Rebuild everything the course website shows: figures, then the static site in docs/.
# Run from anywhere after changing any README, figure.json or practice set, then commit docs/.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/figures/build_figures.py
python3 tools/check_quiz.py || { echo "fix quiz errors first"; exit 1; }
python3 tools/check_journey.py || { echo "fix journey errors first"; exit 1; }
python3 portal/server.py --export docs
