"""Sign-in backdrop (2.2.1): the pencil sketch of Bangladesh behind /login, /signup, /forgot and /reset.
It is decorative, loads from one external script (the CSP allows no inline code), has no paddy ear, no orange, no
third-party fonts and no network calls, and it is not on any other page."""
import os
import re

import pytest

from conftest import make_user

STATIC = os.path.join(os.path.dirname(__file__), '..', 'app', 'static')
JS = open(os.path.join(STATIC, 'login-sketch.js'), encoding='utf-8').read()


@pytest.mark.parametrize('path', ['/login', '/signup', '/forgot', '/reset'])
def test_sketch_on_sign_in_pages(client, db, path):
    if path == '/reset':
        from app.security import new_token
        path += '?token=' + new_token(db, make_user(db, 'sk_reset'), 'reset', 30)
        db.commit()
    r = client.get(path)
    assert r.status_code == 200
    html = r.text
    assert 'class="has-sketch"' in html
    assert '<script src="/static/login-sketch.js" defer></script>' in html
    assert re.search(r'<canvas id="sketch"[^>]*aria-hidden="true"', html)
    assert not re.search(r'<script(?![^>]*\bsrc=)[^>]*>', html), 'inline script'
    assert '<form method="post"' in html   # the form is still there


def test_sketch_not_on_other_pages(db, login):
    make_user(db, 'sk_teacher', role='teacher')
    html = login('sk_teacher').get('/teacher').text
    assert 'login-sketch.js' not in html and 'has-sketch' not in html


def test_sketch_script_content():
    low = JS.lower()
    for banned in ('paddy', 'ধান', 'fonts.googleapis', 'caveat', 'fetch(', 'xmlhttprequest', 'localstorage', 'sendbeacon'):
        assert banned not in low, banned
    # no orange or rust ink: every rgb triple must be a grey/ash/navy/slate tone (red channel never dominates)
    for r, g, b in re.findall(r"'(\d+),\s*(\d+),\s*(\d+)'", JS):
        r, g, b = int(r), int(g), int(b)
        assert not (r > g + 25 and r > b + 25), (r, g, b)
    assert "prefers-reduced-motion: reduce" in JS and 'visibilitychange' in JS
