#!/usr/bin/env python3
"""Check weekly journey files (weeks/week-NN/journey.json) so every card stays small and simple.

    python3 tools/check_journey.py                 # every journey.json in the repo
    python3 tools/check_journey.py path/to/journey.json

Rules: docs/journey-format.md. Exit code 1 if any file has errors.
"""
import glob
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

LIMITS = {          # field: maximum characters
    'title': 60, 'intro': 200,
    'label': 18, 'm_title': 48, 'why': 120, 'do': 100, 'dont': 90, 'done_when': 90,
    'submit_what': 90, 'submit_where': 100, 'link_text': 28,
}
MAX_DO, MAX_DONT, MAX_LINKS, MAX_TABS = 3, 2, 2, 3
MIN_MILESTONES, MAX_MILESTONES = 4, 10
KINDS = ('step', 'submission')


def slug(text):
    """The id Python-Markdown's toc extension gives a heading."""
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode()
    text = re.sub(r'[^\w\s-]', '', text).strip().lower()
    return re.sub(r'[-\s]+', '-', text)


def anchors(md_path):
    ids, fence = set(), False
    for line in open(md_path, encoding='utf-8'):
        if line.startswith('```'):
            fence = not fence
        elif not fence and re.match(r'#{1,6} ', line):
            ids.add(slug(line.lstrip('#').strip()))
    return ids


def check_href(href, week_dir, where, errors):
    if re.match(r'^https?://', href) or href == 'lms:':
        return
    m = re.fullmatch(r'practice:(\d)', href)
    if m:
        if m.group(1) != '1':
            errors.append(f'{where}: only practice set 1 is public; link sets 2-3 through "lms:"')
        elif not os.path.exists(os.path.join(week_dir, 'practice', 'set-1.json')):
            errors.append(f'{where}: practice/set-1.json does not exist')
        return
    path, _, anchor = href.partition('#')
    full = os.path.normpath(os.path.join(week_dir, path))
    if not os.path.exists(full):
        errors.append(f'{where}: link target not found: {href}')
    elif anchor and full.endswith('.md') and anchor not in anchors(full):
        errors.append(f'{where}: no heading #{anchor} in {path}')


def too_long(value, limit, where, errors):
    if not isinstance(value, str) or not value.strip():
        errors.append(f'{where}: missing or empty')
    elif len(value) > limit:
        errors.append(f'{where}: {len(value)} characters, at most {limit}')
    else:
        for s in re.split(r'(?<=[.!?])\s+', value):
            if len(s.split()) > 20:
                errors.append(f'{where}: a sentence over 20 words; keep cards simple')


def check(path):
    errors = []
    try:
        j = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError) as e:
        return [f'cannot read: {e}']
    week_dir = os.path.dirname(os.path.abspath(path))
    if j.get('format') != 1:
        errors.append('"format" must be 1')
    found = re.findall(r'week-(\d{2})', week_dir)
    if not isinstance(j.get('week'), int) or (found and j['week'] != int(found[-1])):
        errors.append(f'"week" is {j.get("week")!r} but the file is in week-{found[-1] if found else "?"}')
    too_long(j.get('title'), LIMITS['title'], 'title', errors)
    if 'intro' in j:
        too_long(j['intro'], LIMITS['intro'], 'intro', errors)
    if 'more_detail' in j:
        check_href(j['more_detail'], week_dir, 'more_detail', errors)
    ms = j.get('milestones')
    if not isinstance(ms, list) or not MIN_MILESTONES <= len(ms) <= MAX_MILESTONES:
        return errors + [f'"milestones" must be a list of {MIN_MILESTONES} to {MAX_MILESTONES} items']
    ids = set()
    for i, m in enumerate(ms, 1):
        w = f'milestone {i} ({m.get("id", "?")})'
        mid = m.get('id')
        if not isinstance(mid, str) or not re.fullmatch(r'[a-z0-9-]{1,30}', mid) or mid in ids:
            errors.append(f'{w}: "id" must be unique, lowercase letters, digits and dashes')
        ids.add(mid)
        if m.get('kind') not in KINDS:
            errors.append(f'{w}: "kind" must be one of {KINDS}')
        too_long(m.get('label'), LIMITS['label'], f'{w} label', errors)
        too_long(m.get('title'), LIMITS['m_title'], f'{w} title', errors)
        too_long(m.get('why'), LIMITS['why'], f'{w} why', errors)
        too_long(m.get('done_when'), LIMITS['done_when'], f'{w} done_when', errors)
        if not isinstance(m.get('minutes'), int) or not 1 <= m['minutes'] <= 180:
            errors.append(f'{w}: "minutes" must be a whole number from 1 to 180')
        do, dont = m.get('do'), m.get('dont', [])
        if not isinstance(do, list) or not 1 <= len(do) <= MAX_DO:
            errors.append(f'{w}: "do" needs 1 to {MAX_DO} steps')
        else:
            for k, s in enumerate(do, 1):
                too_long(s, LIMITS['do'], f'{w} do {k}', errors)
        if not isinstance(dont, list) or len(dont) > MAX_DONT:
            errors.append(f'{w}: "dont" has at most {MAX_DONT} items')
        else:
            for k, s in enumerate(dont, 1):
                too_long(s, LIMITS['dont'], f'{w} dont {k}', errors)
        sub = m.get('submit')
        if m.get('kind') == 'submission':
            if not isinstance(sub, dict):
                errors.append(f'{w}: a submission needs "submit": {{"what", "where"}}')
            else:
                too_long(sub.get('what'), LIMITS['submit_what'], f'{w} submit.what', errors)
                too_long(sub.get('where'), LIMITS['submit_where'], f'{w} submit.where', errors)
        elif sub is not None:
            errors.append(f'{w}: only a submission has "submit"')
        links, tabs = m.get('links', []), m.get('tabs', [])
        if len(links) + (1 if tabs else 0) > MAX_LINKS:
            errors.append(f'{w}: at most {MAX_LINKS} links (a set of tabs counts as one)')
        if len(tabs) > MAX_TABS:
            errors.append(f'{w}: at most {MAX_TABS} tabs')
        for k, ln in enumerate(links + tabs, 1):
            if not isinstance(ln, dict) or not ln.get('href'):
                errors.append(f'{w} link {k}: needs "text" and "href"')
                continue
            too_long(ln.get('text'), LIMITS['link_text'], f'{w} link {k} text', errors)
            check_href(ln['href'], week_dir, f'{w} link {k}', errors)
    return errors


def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, 'weeks', 'week-*', 'journey.json')))
    bad = 0
    for f in files:
        errors = check(f)
        print(f'{os.path.relpath(f, ROOT)}: ' + ('OK' if not errors else 'ERRORS'))
        for e in errors:
            print('  error: ' + e)
        bad += bool(errors)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
