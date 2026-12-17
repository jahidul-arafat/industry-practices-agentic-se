"""Import quiz content from the repo into the database.

weeks/week-NN/quiz.json            -> the graded quiz of week NN   (key week-NN/graded)
weeks/week-NN/practice/set-K.json  -> practice set K of week NN    (key week-NN/practice-K)

New quizzes arrive LOCKED. Lock state, windows, attempt limits and every attempt stay in the
database; a sync only updates the questions. Attempts keep a copy of the questions they were
answered against, so editing a file later never changes an old score.
"""
import glob
import hashlib
import json
import os
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config, quizfmt
from .models import Quiz, now


def find_files(content_dir):
    out = []
    for path in sorted(glob.glob(os.path.join(content_dir, 'weeks', 'week-[0-9][0-9]', 'quiz.json'))):
        week = int(re.search(r'week-(\d{2})', path).group(1))
        out.append((f'week-{week:02d}/graded', 'graded', week, 0, path))
    for path in sorted(glob.glob(os.path.join(content_dir, 'weeks', 'week-[0-9][0-9]', 'practice', 'set-[1-3].json'))):
        week = int(re.search(r'week-(\d{2})', path).group(1))
        n = int(re.search(r'set-(\d)\.json$', path).group(1))
        out.append((f'week-{week:02d}/practice-{n}', 'practice', week, n, path))
    return out


def sync(db: Session, content_dir=None, log=print):
    content_dir = content_dir or config.CONTENT_DIR
    seen, problems = set(), 0
    for key, kind, week, set_no, path in find_files(content_dir):
        rel = os.path.relpath(path, content_dir)
        try:
            raw = open(path, 'rb').read()
            content = json.loads(raw.decode('utf-8-sig'))
        except (OSError, ValueError) as e:
            log(f'SKIP {rel}: cannot read ({e})')
            problems += 1
            continue
        errors, _ = quizfmt.validate(content, kind)
        if errors:
            log(f'SKIP {rel}: ' + '; '.join(errors[:5]))
            problems += 1
            continue
        content.setdefault('kind', kind)
        content['week'] = week
        h = hashlib.sha256(raw).hexdigest()
        quiz = db.scalar(select(Quiz).where(Quiz.key == key))
        seen.add(key)
        if quiz is None:
            quiz = Quiz(key=key, week=week, kind=kind, set_no=set_no, locked=True,
                        max_attempts=1 if kind == 'graded' else config.PRACTICE_ATTEMPTS,
                        show_results='immediate')
            db.add(quiz)
            log(f'NEW  {key} ({rel}), locked')
        elif quiz.content_hash != h or not quiz.present:
            log(f'UPD  {key} ({rel})')
        quiz.title = str(content.get('title', key))[:300]
        quiz.content = content
        quiz.content_hash = h
        quiz.source_path = rel
        quiz.is_sample = bool(content.get('sample'))
        quiz.present = True
        quiz.synced_at = now()
    for quiz in db.scalars(select(Quiz).where(Quiz.present.is_(True))):
        if quiz.key not in seen:
            quiz.present = False
            log(f'GONE {quiz.key}: file no longer in the repo (attempts are kept)')
    db.commit()
    return problems


def figure_file(quiz: Quiz, q, content_dir=None):
    """Absolute path of a question's figure, or None. Only files inside the quiz's own folder."""
    fig = q.get('figure') or {}
    src = fig.get('src')
    if not src:
        return None
    base = os.path.abspath(os.path.join(content_dir or config.CONTENT_DIR, os.path.dirname(quiz.source_path)))
    path = os.path.abspath(os.path.join(base, src))
    if not path.startswith(base + os.sep) or not path.lower().endswith(quizfmt.FIGURE_EXT) or not os.path.isfile(path):
        return None
    return path
