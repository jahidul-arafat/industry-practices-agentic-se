#!/usr/bin/env python3
"""Validate weekly quiz.json files (format in docs/quiz-format.md).

Usage: python3 tools/check_quiz.py [quiz.json ...]   (no arguments: every weeks/*/quiz.json)
Exit code 1 if any file has an error.
"""
import collections
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def check(path):
    errors, warnings = [], []
    try:
        q = json.load(open(path, encoding='utf-8-sig'))
    except (OSError, ValueError) as e:
        return [f'cannot read JSON: {e}'], []
    for key in ('week', 'title', 'questions'):
        if key not in q:
            errors.append(f'missing "{key}"')
    qs = q.get('questions', [])
    if not 12 <= len(qs) <= 15:
        warnings.append(f'{len(qs)} questions (aim for 12-15)')
    ids = collections.Counter(x.get('id') for x in qs)
    for i, n in ids.items():
        if n > 1:
            errors.append(f'duplicate id {i}')
    spread = collections.Counter()
    for x in qs:
        tag = x.get('id', '?')
        for key in ('id', 'question', 'options', 'answer', 'explanation'):
            if key not in x:
                errors.append(f'{tag}: missing "{key}"')
        opts = x.get('options', [])
        if len(opts) != 4:
            errors.append(f'{tag}: needs 4 options, has {len(opts)}')
        if len(set(opts)) != len(opts):
            errors.append(f'{tag}: duplicate options')
        a = x.get('answer')
        if not isinstance(a, int) or not 0 <= a < len(opts):
            errors.append(f'{tag}: answer must be an index 0-{len(opts) - 1}')
        else:
            spread[a] += 1
        if x.get('co') and not re.fullmatch(r'CO[1-7]', x['co']):
            errors.append(f'{tag}: co must be CO1-CO7')
        if any(re.search(r'all of the above|none of the above', o, re.I) for o in opts):
            warnings.append(f'{tag}: avoid "all/none of the above"')
        for s in re.split(r'(?<=[.!?])\s+', x.get('explanation', '') + ' ' + x.get('question', '')):
            if len(s.split()) > 30:
                warnings.append(f'{tag}: sentence over 30 words')
    if qs and max(spread.values() or [0]) > 0.5 * len(qs):
        warnings.append(f'correct answers bunched: {dict(sorted(spread.items()))}')
    return errors, warnings


def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, 'weeks', '*', 'quiz.json')))
    bad = False
    for f in files:
        errors, warnings = check(f)
        print(f'{os.path.relpath(f, ROOT)}: {"OK" if not errors else "ERRORS"}')
        for e in errors:
            print('  error:', e)
        for w in warnings:
            print('  warning:', w)
        bad |= bool(errors)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
