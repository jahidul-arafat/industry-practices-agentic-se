"""Templates and small display helpers."""
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import Request
from fastapi.templating import Jinja2Templates

from . import __version__, config, logic, quizfmt
from .security import csrf_token, pop_flash

TZ = ZoneInfo(config.TIMEZONE)
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), 'templates'))


def fmt_dt(d, with_time=True):
    if not d:
        return ''
    d = d.astimezone(TZ)
    return d.strftime('%d %b %Y, %H:%M') if with_time else d.strftime('%d %b %Y')


def local_input(d):
    """Value for an <input type=datetime-local> in course time."""
    return d.astimezone(TZ).strftime('%Y-%m-%dT%H:%M') if d else ''


def parse_local(text):
    """Read a datetime-local value typed in course time (Asia/Dhaka) into an aware datetime."""
    text = (text or '').strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text).replace(tzinfo=TZ)
    except ValueError:
        return None


templates.env.filters.update(dt=fmt_dt, date=lambda d: fmt_dt(d, False), local_input=local_input, size=logic.human_size,
                             num=lambda x: ('%g' % round(x, 2)) if x is not None else '–')
templates.env.globals.update(version=__version__, course_site=config.COURSE_SITE, state_text=logic.STATE_TEXT,
                             type_labels=quizfmt.TYPE_LABELS, answer_text=quizfmt.answer_text, response_text=quizfmt.response_text,
                             allowed_ext=config.ALLOWED_EXT, max_files=config.MAX_FILES, max_mb=config.MAX_FILE_BYTES // (1024 * 1024))


def render(request: Request, name, status_code=200, **ctx):
    ctx.setdefault('user', getattr(request.state, 'user', None))
    ctx['csrf'] = csrf_token(request)
    ctx['flashes'] = pop_flash(request)
    ctx['request'] = request
    return templates.TemplateResponse(request, name, ctx, status_code=status_code)
