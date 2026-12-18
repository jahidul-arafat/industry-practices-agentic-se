"""Import quiz content into the database.

ASSESSMENTS_DIR/weeks/week-NN/quiz.json        -> the graded quiz of week NN  (key week-NN/graded)
    a PRIVATE folder on the server, filled from the private assessments repo by tools/sync_assessments.sh
ASSESSMENTS_DIR/weeks/week-NN/practice/set-2.json, set-3.json  -> practice sets 2 and 3 (private: LMS only)
CONTENT_DIR/weeks/week-NN/practice/set-1.json  -> practice set 1 of week NN  (key week-NN/practice-1)
    the public course files baked into the image. Anything else there (a quiz.json, set-2, set-3) is ignored.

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


def find_files(content_dir, assessments_dir):
    out = []
    for path in sorted(glob.glob(os.path.join(assessments_dir, 'weeks', 'week-[0-9][0-9]', 'quiz.json'))):
        week = int(re.search(r'week-(\d{2})', path).group(1))
        out.append((f'week-{week:02d}/graded', 'graded', week, 0, path))
    paths = sorted(glob.glob(os.path.join(content_dir, 'weeks', 'week-[0-9][0-9]', 'practice', 'set-1.json'))
                   + glob.glob(os.path.join(assessments_dir, 'weeks', 'week-[0-9][0-9]', 'practice', 'set-[23].json')))
    for path in paths:
        week = int(re.search(r'week-(\d{2})', path).group(1))
        n = int(re.search(r'set-(\d)\.json$', path).group(1))
        out.append((f'week-{week:02d}/practice-{n}', 'practice', week, n, path))
    return out


def _graded_default(db):
    from . import policy
    return int(policy.course_default('graded_attempts') or 1)


def is_private(kind, set_no):
    return kind == 'graded' or set_no > 1


def root_for(kind, content_dir=None, assessments_dir=None, set_no=0):
    return (assessments_dir or config.ASSESSMENTS_DIR) if is_private(kind, set_no) else (content_dir or config.CONTENT_DIR)


def repo_course(db: Session):
    """The course the repo content belongs to (2.0: the course whose settings say sync_repo; normally course 1)."""
    from .models import Course
    for c in db.query(Course).order_by(Course.id):
        if (c.settings or {}).get('sync_repo'):
            return c
    return None


def sync(db: Session, content_dir=None, assessments_dir=None, log=print):
    course = repo_course(db)
    if course is None:
        log('NOTE no course is linked to the content repo (courses.settings.sync_repo): nothing imported')
        return 0
    from . import ctx
    with ctx.using(course.id):
        problems = _sync(db, course, content_dir, assessments_dir, log)
        try:                                     # 2.2: the weekly reflection and team charter, built once from the course's own files
            from . import forms
            if forms.ensure_course_defaults(db, log):
                db.commit()
        except Exception as e:                   # never let this stop a content sync
            db.rollback()
            log(f'NOTE could not create the default reflection/charter: {e}')
        return problems


def _sync(db: Session, course, content_dir=None, assessments_dir=None, log=print):
    content_dir = content_dir or config.CONTENT_DIR
    assessments_dir = assessments_dir or config.ASSESSMENTS_DIR
    have = {'graded': os.path.isdir(os.path.join(assessments_dir, 'weeks')), 'practice': os.path.isdir(os.path.join(content_dir, 'weeks'))}
    if not have['graded']:
        log(f'NOTE no private assessments folder at {assessments_dir}: graded quizzes are not imported (existing ones are kept)')
    seen, problems = set(), 0
    for key, kind, week, set_no, path in find_files(content_dir, assessments_dir):
        rel = os.path.relpath(path, root_for(kind, content_dir, assessments_dir, set_no))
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
        quiz = db.scalar(select(Quiz).where(Quiz.course_id == course.id, Quiz.key == key))
        seen.add(key)
        if quiz is None:
            quiz = Quiz(course_id=course.id, source='repo', key=key, week=week, kind=kind, set_no=set_no, locked=True,
                        max_attempts=_graded_default(db) if kind == 'graded' else config.PRACTICE_ATTEMPTS,
                        show_results='after_release' if kind == 'graded' else 'immediate')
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
    from . import settings as _settings
    commit = ''
    try:
        commit = open(os.path.join(assessments_dir, 'COMMIT'), encoding='utf-8').read().strip()[:80]
    except OSError:
        pass
    _settings.put(db, 'sync_status', {'at': now().isoformat(), 'private_commit': commit, 'private_folder': have['graded'],
                                      'quizzes': len(seen), 'problems': problems})
    for quiz in db.scalars(select(Quiz).where(Quiz.course_id == course.id, Quiz.source == 'repo', Quiz.present.is_(True))):
        if quiz.key not in seen and have['graded' if is_private(quiz.kind, quiz.set_no) else 'practice']:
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
    if quiz.source in ('portal', 'import'):        # figures uploaded in the portal live with the uploads
        base = os.path.abspath(os.path.join(config.UPLOAD_DIR, '_figures', str(quiz.id)))
    else:
        base = os.path.abspath(os.path.join(root_for(quiz.kind, content_dir, None, quiz.set_no), os.path.dirname(quiz.source_path)))
    path = os.path.abspath(os.path.join(base, src))
    if not path.startswith(base + os.sep) or not path.lower().endswith(quizfmt.FIGURE_EXT) or not os.path.isfile(path):
        return None
    return path
