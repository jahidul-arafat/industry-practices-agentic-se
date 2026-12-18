"""Login, passwords, sessions, CSRF and rate limiting."""
from app.models import AuditLog, User
from conftest import PASSWORD, Client, make_user


def test_login_and_role_home(db, login):
    make_user(db, 'stu')
    make_user(db, 'teach', role='faculty')
    s = login('stu')
    assert s.get('/', follow_redirects=False).headers['location'] == '/student'
    t = login('teach')
    assert t.get('/', follow_redirects=False).headers['location'] == '/teacher'


def test_login_by_email_case_insensitive(db, client):
    make_user(db, 'stu')
    client.get('/login')
    r = client.post('/login', {'username': 'STU@example.edu', 'password': PASSWORD})
    assert r.status_code == 303


def test_wrong_password_and_unknown_user_look_the_same(db, client):
    make_user(db, 'stu')
    a = client.post('/login', {'username': 'stu', 'password': 'nope-nope-nope'})
    b = client.post('/login', {'username': 'ghost', 'password': 'nope-nope-nope'})
    assert a.status_code == b.status_code == 401
    assert 'Wrong username or password' in a.text and 'Wrong username or password' in b.text


def test_rate_limit_after_five_failures(db, client):
    make_user(db, 'stu')
    for _ in range(5):
        assert client.post('/login', {'username': 'stu', 'password': 'wrong-password'}).status_code == 401
    r = client.post('/login', {'username': 'stu', 'password': PASSWORD})
    assert r.status_code == 429      # even the right password is refused while blocked


def test_pages_need_login(client):
    for url in ('/student', '/teacher', '/teacher/students', '/student/tasks'):
        r = client.get(url, follow_redirects=False)
        assert r.status_code == 303 and r.headers['location'].startswith('/login')


def test_csrf_required(db, login):
    make_user(db, 'teach', role='faculty')
    t = login('teach')
    r = t.post('/teacher/students/add', {'student_id': '1', 'full_name': 'X', 'username': 'xxx', 'csrf': 'forged'})
    assert r.status_code == 403
    r = t.post('/teacher/students/add', {'student_id': '1', 'full_name': 'X', 'username': 'xxx'}, csrf=False)
    assert r.status_code == 403
    assert db.query(User).filter_by(username='xxx').count() == 0


def test_first_login_forces_password_change(db, client):
    make_user(db, 'stu', must_change=True)
    client.get('/login')
    r = client.post('/login', {'username': 'stu', 'password': PASSWORD})
    assert r.headers['location'] == '/account/password'
    assert client.get('/student', follow_redirects=False).headers['location'] == '/account/password'
    client.get('/account/password')
    bad = client.post('/account/password', {'current': PASSWORD, 'new': 'short', 'confirm': 'short'})
    assert bad.status_code == 400
    ok = client.post('/account/password', {'current': PASSWORD, 'new': 'a-much-better-pass', 'confirm': 'a-much-better-pass'})
    assert ok.status_code == 303
    assert client.get('/student', follow_redirects=False).status_code == 200
    db.expire_all()
    assert not db.query(User).filter_by(username='stu').one().must_change_password


def test_password_reset_by_teacher_signs_student_out(db, login):
    stu = make_user(db, 'stu')
    make_user(db, 'teach', role='faculty')
    s = login('stu')
    t = login('teach')
    t.get(f'/teacher/student/{stu.id}')
    r = t.post(f'/teacher/student/{stu.id}/reset-password')
    assert r.status_code == 200 and 'shown only once' in r.text
    new_pw = r.text.split('class="pw">')[1].split('<')[0]
    # the old session is gone, the old password fails, the new one works and must be changed
    assert s.get('/student', follow_redirects=False).status_code == 303
    assert Client().login('stu').status_code == 401
    c = Client()
    c.get('/login')
    assert c.post('/login', {'username': 'stu', 'password': new_pw}).headers['location'] == '/account/password'
    assert db.query(AuditLog).filter_by(action='password_reset').count() == 1


def test_teacher_removes_student_from_course_only(db, login):
    """2.1 (LMS audit A1/A8): a teacher removes a student from THEIR course; the account stays usable elsewhere.
    Deactivating a whole account is an admin action."""
    stu = make_user(db, 'stu')
    make_user(db, 'teach', role='faculty')
    s = login('stu')
    t = login('teach')
    t.get(f'/teacher/student/{stu.id}')
    t.post(f'/teacher/student/{stu.id}/active')
    assert s.get('/student', follow_redirects=False).status_code in (303, 403)     # no longer in the course
    assert Client().login('stu').status_code == 303                                # the account still works
    assert 'Removed from this course' in t.get('/teacher/students').text
    t.post(f'/teacher/student/{stu.id}/active')                                    # and back
    assert s.get('/student', follow_redirects=False).status_code == 200


def test_open_redirect_blocked(db, client):
    make_user(db, 'stu')
    client.get('/login')
    r = client.post('/login', {'username': 'stu', 'password': PASSWORD, 'next': '//evil.example/x'})
    assert r.headers['location'] == '/student'


def test_security_headers(client):
    r = client.get('/login')
    assert "frame-ancestors 'none'" in r.headers['content-security-policy']
    assert r.headers['x-frame-options'] == 'DENY'
