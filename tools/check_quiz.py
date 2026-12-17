#!/usr/bin/env python3
"""Validate quiz files (format v2 in docs/quiz-format.md; v1 files are still valid).

Usage: python3 tools/check_quiz.py [file.json ...]
       no arguments: every practice set in this repo (only weeks/*/practice/set-1.json is allowed here)
       graded quizzes and practice sets 2-3 live in the PRIVATE repo agentic-se-assessments; check them by passing their paths
       (tools/sync_assessments.sh does this before every sync).
Exit code 1 if any file has an error, or if a graded quiz (quiz.json) is found inside this public repo.
Uses the same engine as the LMS (lms/app/quizfmt.py).
"""
import collections
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'lms', 'app'))
import quizfmt  # noqa: E402


def kind_of(path):
    return 'practice' if os.path.basename(os.path.dirname(path)) == 'practice' else 'graded'


def check(path):
    try:
        q = json.load(open(path, encoding='utf-8-sig'))
    except (OSError, ValueError) as e:
        return [f'cannot read JSON: {e}'], []
    kind = kind_of(path)
    errors, warnings = quizfmt.validate(q, kind)
    inside_public = os.path.abspath(path).startswith(ROOT + os.sep) and os.sep + 'fixtures' + os.sep not in os.path.abspath(path)
    if kind == 'graded' and inside_public:
        errors.append('graded quizzes must not be in the public repo: move it to the private agentic-se-assessments repo')
    if kind == 'practice' and inside_public and os.path.basename(path) != 'set-1.json':
        errors.append('only practice set 1 is public: sets 2 and 3 belong in the private agentic-se-assessments repo')
    if kind == 'practice':
        m = re.fullmatch(r'set-([123])\.json', os.path.basename(path))
        if not m:
            errors.append('practice files are named set-1.json, set-2.json or set-3.json')
        elif q.get('set') != int(m.group(1)):
            errors.append(f'"set" should be {m.group(1)} to match the file name')
    week_dirs = re.findall(r'week-(\d{2})', path)  # the last one: a clone's own path may contain week-NN too
    if week_dirs and q.get('week') != int(week_dirs[-1]):
        errors.append(f'"week" is {q.get("week")} but the file is in week-{week_dirs[-1]}')
    qs = q.get('questions') or []
    lo, hi = (12, 15) if kind == 'graded' else (5, 15)
    if not lo <= len(qs) <= hi:
        warnings.append(f'{len(qs)} questions (aim for {lo}-{hi})')
    spread = collections.Counter()
    for x in qs if isinstance(qs, list) else []:
        if not isinstance(x, dict):
            continue
        tag = x.get('id', '?')
        if quizfmt.qtype(x) == 'single':
            if isinstance(x.get('options'), list) and len(x['options']) != 4:
                warnings.append(f'{tag}: single choice usually has 4 options, this has {len(x["options"])}')
            if isinstance(x.get('answer'), int):
                spread[x['answer']] += 1
        fig = x.get('figure')
        if isinstance(fig, dict) and isinstance(fig.get('src'), str) and not os.path.isfile(os.path.join(os.path.dirname(path), fig['src'])):
            errors.append(f'{tag}: figure file not found: {fig["src"]}')
        for s in re.split(r'(?<=[.!?])\s+', str(x.get('explanation', '')) + ' ' + str(x.get('question', ''))):
            if len(s.split()) > 30:
                warnings.append(f'{tag}: sentence over 30 words')
    n_single = sum(spread.values())
    if n_single >= 4 and max(spread.values()) > 0.5 * n_single:
        warnings.append(f'correct answers bunched: {dict(sorted(spread.items()))}')
    return errors, warnings


def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, 'weeks', '**', 'quiz.json'), recursive=True)
                                   + glob.glob(os.path.join(ROOT, 'weeks', '*', 'practice', '*.json')))
    bad = False
    for f in files:
        errors, warnings = check(f)
        print(f'{os.path.relpath(os.path.abspath(f), ROOT)}: {"OK" if not errors else "ERRORS"}')
        for e in errors:
            print('  error:', e)
        for w in warnings:
            print('  warning:', w)
        bad |= bool(errors)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
