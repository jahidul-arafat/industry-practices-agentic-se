"""Files that both portals serve: question figures and submitted files, each behind an access check."""
import mimetypes
import urllib.parse

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from .. import logic
from ..db import get_db
from ..models import Attempt, Quiz, SubmissionFile
from ..security import require_user
from ..scope import scoped_any
from ..sync import figure_file

router = APIRouter()


def find_question(content, qid):
    return next((q for q in (content or {}).get('questions', []) if q.get('id') == qid), None)


@router.get('/figure/{quiz_id}/{qid}')
def figure(quiz_id: int, qid: str, attempt: int = 0, user=Depends(require_user), db: Session = Depends(get_db)):
    quiz = scoped_any(db, Quiz, quiz_id)
    if not quiz:
        raise HTTPException(404)
    content = quiz.content
    if attempt:
        a = db.get(Attempt, attempt)
        if not a or a.quiz_id != quiz.id or (a.user_id != user.id and not user.is_grader):
            raise HTTPException(404)
        content = a.snapshot
    elif not user.is_grader and logic.quiz_state(quiz) != 'open':
        raise HTTPException(404)
    q = find_question(content, qid)
    path = figure_file(quiz, q) if q else None
    if not path:
        raise HTTPException(404)
    ctype = 'image/svg+xml' if path.lower().endswith('.svg') else (mimetypes.guess_type(path)[0] or 'application/octet-stream')
    return FileResponse(path, media_type=ctype, headers={'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'"})


def download(f: SubmissionFile):
    name = urllib.parse.quote(f.original_name)
    return FileResponse(logic.file_path(f), media_type='application/octet-stream',
                        headers={'Content-Disposition': f"attachment; filename*=UTF-8''{name}"})


@router.get('/file/{file_id}')
def get_file(file_id: int, user=Depends(require_user), db: Session = Depends(get_db)):
    f = scoped_any(db, SubmissionFile, file_id)
    if not f or (f.submission.user_id != user.id and not user.is_grader):
        raise HTTPException(404)
    return download(f)
