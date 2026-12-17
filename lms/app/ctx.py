"""The current course of a request (or of a background job).

The middleware stores the request here; the login dependency resolves which course the user is in (session, membership)
and puts it on request.state.course_id. Background jobs say which course they work on with `using(course_id)`.
Everything course-scoped (settings, membership-based queries, team and student ID) reads `course_id()`.
"""
import contextlib
import contextvars

_request = contextvars.ContextVar('lms_request', default=None)
_override = contextvars.ContextVar('lms_course', default=None)


def set_request(request):
    return _request.set(request)


def request():
    return _request.get()


_home = []


def home_course_id():
    """The first course (course 1 after the move to 2.0): used by code that runs outside any request or job context,
    such as the command line. Inside a request the course always comes from the login (never this fallback)."""
    if not _home:
        from .db import SessionLocal
        from .models import Course
        s = SessionLocal()
        try:
            c = s.query(Course.id).order_by(Course.id).first()
        finally:
            s.close()
        if not c:
            return None
        _home.append(c[0])
    return _home[0]


def reset_home():
    _home.clear()


def course_id():
    o = _override.get()
    if o is not None:
        return o
    r = _request.get()
    if r is not None:
        return getattr(r.state, 'course_id', None)
    return home_course_id()


@contextlib.contextmanager
def using(cid):
    tok = _override.set(cid)
    try:
        yield
    finally:
        _override.reset(tok)
