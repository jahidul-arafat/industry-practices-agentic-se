from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import User, now
from ..security import (audit, clear_login_failures, client_ip, csrf_protect, current_user, flash, hash_password, login_blocked,
                        login_session, logout_session, password_problem, record_login_failure, require_user, verify_password)
from ..web import render

router = APIRouter(dependencies=[Depends(csrf_protect)])


def home_for(user):
    return '/teacher' if user.is_staff else '/student'


def safe_next(nxt):
    return nxt if nxt and nxt.startswith('/') and not nxt.startswith('//') and '\\' not in nxt else None


@router.get('/')
def index(user=Depends(current_user)):
    return RedirectResponse(home_for(user) if user else '/login', status_code=303)


@router.get('/login')
def login_page(request: Request, next: str = '', user=Depends(current_user)):
    if user:
        return RedirectResponse(home_for(user), status_code=303)
    return render(request, 'login.html', next=safe_next(next) or '')


@router.post('/login')
def login(request: Request, username: str = Form(''), password: str = Form(''), next: str = Form(''), db: Session = Depends(get_db)):
    username = username.strip()[:200]
    ip = client_ip(request)
    if login_blocked(db, username, ip):
        return render(request, 'login.html', status_code=429, next=next, username=username,
                      error='Too many failed tries. Wait 15 minutes, or ask your teacher to reset your password.')
    user = db.scalar(select(User).where(or_(func.lower(User.username) == username.lower(), func.lower(User.email) == username.lower())))
    ok = verify_password(password, user.password_hash if user else None)
    if not user or not ok or not user.active:
        record_login_failure(db, username, ip)
        return render(request, 'login.html', status_code=401, next=next, username=username,
                      error='Wrong username or password.' if not user or not ok else 'This account is not active. Ask your teacher.')
    clear_login_failures(db, username)
    user.last_login_at = now()
    audit(db, request, user, 'login')
    db.commit()
    login_session(request, user)
    if user.must_change_password:
        return RedirectResponse('/account/password', status_code=303)
    return RedirectResponse(safe_next(next) or home_for(user), status_code=303)


@router.post('/logout')
def logout(request: Request):
    logout_session(request)
    return RedirectResponse('/login', status_code=303)


@router.get('/account/password')
def password_page(request: Request, user=Depends(require_user)):
    return render(request, 'password.html', user=user)


@router.post('/account/password')
def change_password(request: Request, current: str = Form(''), new: str = Form(''), confirm: str = Form(''),
                    user=Depends(require_user), db: Session = Depends(get_db)):
    error = None
    if not verify_password(current, user.password_hash):
        error = 'Your current password is not right.'
    elif new != confirm:
        error = 'The two new passwords are not the same.'
    elif new == current:
        error = 'Choose a new password, different from the current one.'
    else:
        error = password_problem(new, user)
    if error:
        return render(request, 'password.html', status_code=400, user=user, error=error)
    user.password_hash = hash_password(new)
    user.must_change_password = False
    user.session_version += 1   # signs out every other session of this user
    audit(db, request, user, 'password_change', f'user:{user.id}')
    db.commit()
    login_session(request, user)
    flash(request, 'Your password was changed.')
    return RedirectResponse(home_for(user), status_code=303)
