"""Learning materials (/materials): the course pages served by the LMS, safely, with links pointing back into the LMS."""
import pytest
from sqlalchemy.orm.attributes import flag_modified

from app import courses, ctx, materials, policy
from app.models import Course, Term
from conftest import make_user


def hide_week(db, week):
    c = db.get(Course, 1)
    s = dict(c.settings or {})
    s['weeks'] = {str(week): {'visible': False}}
    c.settings = s
    flag_modified(c, 'settings')
    db.commit()
    policy.clear()


# ---------------- pure functions ----------------

@pytest.mark.parametrize('bad', ['../etc/passwd', 'weeks/../../etc/passwd', '/etc/passwd', 'weeks/week-01/.github/secret.md',
                                 '.git/config', 'weeks\\week-01\\README.md', 'weeks/./week-01'])
def test_clean_rejects_unsafe_paths(bad):
    assert materials.clean(bad) is None
    assert materials.kind(bad) is None


def test_kinds_and_denials():
    assert materials.clean('weeks//week-01/') == 'weeks/week-01'
    assert materials.kind('weeks/week-01/README.md') == 'md'
    assert materials.kind('weeks/week-01') == 'dir'
    assert materials.kind('docs/figures/week-01.svg') == 'file'
    assert materials.kind('weeks/week-01/slides/week-01-slides.pdf') == 'file'
    assert materials.kind('weeks/week-01/stream-b/examples/data.csv') == 'file'
    assert materials.kind('docs/journey/week-01.html') == 'html'
    for denied in ('weeks/week-01/practice/set-1.json', 'weeks/week-01/practice/figures/five-steps.svg', 'weeks/week-01/practice',
                   'weeks/week-01/quiz-notes.md', 'weeks/week-01/missing.md'):
        assert materials.kind(denied) is None, denied
    assert materials.week_of('weeks/week-07/stream-a/README.md') == 7 and materials.week_of('docs/figures/x.svg') is None
    assert materials.teacher_only('weeks/week-01/stream-a/session-plan.md') and materials.teacher_only('weeks/week-01/stream-b/lab-plan.md')
    assert not materials.teacher_only('weeks/week-01/details.md')


def test_link_rewriting(content):
    with ctx.using(1):
        html, title = materials.render_markdown(materials.read('weeks/week-01/README.md'), 'weeks/week-01/README.md')
    assert title == 'Week 1: How industry really works'
    assert 'figure:start' not in html
    assert 'href="/materials/docs/interactive/week-01.html"' in html                    # github.io interactive figure
    assert 'src="/materials/docs/figures/week-01.svg"' in html                          # image, relative ../../docs
    assert 'href="/materials/docs/journey/week-01.html"' in html                        # github.io journey
    assert 'href="/"' in html                                                           # the LMS link
    assert 'href="/materials/weeks/week-01/details.md"' in html                         # relative .md
    assert 'href="/materials/weeks/week-01/homework.md"' in html                        # github.com blob link
    assert 'href="/materials/weeks/week-01/slides/week-01-slides.pdf"' in html
    assert 'href="/materials/README.md"' in html and 'href="/materials/weeks/week-02"' in html   # ../../README.md and a folder
    assert 'href="https://docs.github.com/en/pull-requests" class="external" rel="noopener"' in html
    assert 'href="/materials/weeks/week-01/stream-b/scripts/check-setup.sh"' in html     # scripts are served by the LMS (as text)
    assert 'href="/student/week/1"' in html and 'set-1.json' not in html               # practice sets are taken in the LMS
    assert '<table>' in html


def test_site_paths():
    assert materials.site_target('') == 'README.md'
    assert materials.site_target('journey/week-01.html') == 'docs/journey/week-01.html'
    assert materials.site_target('view/weeks/week-01/README.html') == 'weeks/week-01/README.md'
    assert materials.site_target('quiz/week-01.html') is None
    assert materials.rewrite('javascript:alert(1)', 'README.md') == ('#', False)


# ---------------- pages ----------------

def test_anonymous_redirected_to_login(client):
    for url in ('/materials', '/materials/weeks/week-01/README.md'):
        r = client.c.get(url, follow_redirects=False)
        assert r.status_code == 303 and r.headers['location'].startswith('/login')


def test_index_and_pages_for_a_student(content, login):
    make_user(content, 'stu')
    c = login('stu')
    r = c.get('/materials')
    assert r.status_code == 200 and 'Learning materials' in r.text
    assert 'Week 1: How industry really works' in r.text and 'Week 2: Thinking before building' in r.text
    assert '/materials/weeks/week-01/homework.md' in r.text and 'Slides (PDF)' in r.text
    assert '/materials/README.md' in r.text and '/materials/docs/agentic-toolchain.md' in r.text
    r = c.get('/materials/weeks/week-01')                                  # the folder shows its README
    assert r.status_code == 200 and 'How industry really works' in r.text and 'Week 2' in r.text
    assert c.get('/materials/weeks/week-01/details.md').text.count('<pre>') == 1
    svg = c.get('/materials/docs/figures/week-01.svg')
    assert svg.status_code == 200 and svg.headers['content-type'].startswith('image/svg+xml')
    assert svg.headers['content-security-policy'] == "default-src 'none'; style-src 'unsafe-inline'"
    j = c.get('/materials/docs/journey/week-01.html')
    assert j.status_code == 200 and "script-src 'self' 'unsafe-inline'" in j.headers['content-security-policy']
    assert 'href="/materials/weeks/week-01/README.md"' in j.text            # site links inside the journey point at the LMS
    assert c.get('/materials/weeks/week-01/slides/week-01-slides.pdf').headers['content-type'] == 'application/pdf'
    assert c.get('/materials/weeks/week-01/stream-b/examples').status_code == 200   # folder without README: a list
    assert 'data.csv' in c.get('/materials/weeks/week-01/stream-b/examples').text


@pytest.mark.parametrize('url', ['/materials/../app/main.py', '/materials/%2e%2e/%2e%2e/etc/passwd', '/materials/weeks/%2e%2e/%2e%2e/etc/passwd',
                                 '/materials//etc/passwd', '/materials/weeks/week-01/.github/secret.md',
                                 '/materials/weeks/week-01/practice/set-1.json', '/materials/weeks/week-02/practice/set-1.json',
                                 '/materials/weeks/week-01/practice/figures/five-steps.svg', '/materials/weeks/week-01/quiz-notes.md',
                                 '/materials/weeks/week-01/nope.md'])
def test_traversal_and_denied_files(content, login, url):
    make_user(content, 'stu')
    c = login('stu')
    r = c.get(url, follow_redirects=False)
    assert r.status_code in (404, 303, 307) and 'DOTFILE-SECRET' not in r.text and 'QUIZ-NOTES' not in r.text
    assert '"questions"' not in r.text and 'SECRET_KEY' not in r.text
    if r.status_code != 404:                                               # a client-normalised path must not land on a file either
        assert not r.headers['location'].startswith('/materials/') or c.get(r.headers['location']).status_code in (200, 404)


def test_teacher_notes_staff_only(content, login):
    make_user(content, 'stu')
    make_user(content, 'prof', role='faculty')
    s = login('stu')
    for p in ('stream-a/session-plan.md', 'stream-b/lab-plan.md'):
        r = s.get('/materials/weeks/week-01/' + p)
        assert r.status_code == 404 and 'TEACHER-NOTES' not in r.text
    t = login('prof')
    assert 'TEACHER-NOTES-A' in t.get('/materials/weeks/week-01/stream-a/session-plan.md').text
    assert 'TEACHER-NOTES-B' in t.get('/materials/weeks/week-01/stream-b/lab-plan.md').text
    assert s.get('/materials/weeks/week-01/details.md').status_code == 200


def test_closed_week_hidden_from_students(content, login):
    make_user(content, 'stu')
    make_user(content, 'prof', role='faculty')
    hide_week(content, 3)
    s = login('stu')
    assert 'Design thinking' not in s.get('/materials').text
    for url in ('/materials/weeks/week-03', '/materials/weeks/week-03/README.md'):
        r = s.get(url)
        assert r.status_code == 404 and 'WEEK-THREE-BODY' not in r.text
    assert 'Week 3' not in s.get('/materials/weeks/week-02').text.split('mat-weeknav')[-1]   # no "next week" link to it
    t = login('prof')
    r = t.get('/materials')
    assert 'Design thinking' in r.text and 'hidden from students' in r.text
    assert 'WEEK-THREE-BODY' in t.get('/materials/weeks/week-03').text


def test_course_without_repo_content(content, login):
    t = Term(name='2027-28', position=2)
    content.add(t)
    content.flush()
    other = courses.new_course(content, code='EEE-301', title='Circuits', department='EEE', institution='Uni', term_id=t.id,
                               status='active', settings={}, branding={})
    content.commit()
    u = make_user(content, 'stu')
    courses.enrol(content, u, other.id, 'student')
    content.commit()
    s = login('stu')
    s.get('/c/1?to=student')
    assert 'Week 1: How industry really works' in s.get('/materials').text      # course 1 has the repo content
    s.get(f'/c/{other.id}?to=student')                                          # switch course the way the picker does
    r = s.get('/materials')
    assert r.status_code == 200
    assert 'Your teacher has not added learning materials here yet. Course information is on the' in r.text
    assert '<a href="/student/course">Course page</a>.' in r.text and 'How industry really works' not in r.text
    assert s.get('/materials/weeks/week-01/README.md').status_code == 404


def test_scripts_are_served_as_plain_text(content, login):
    """2.1 audit: setup scripts the weeks hand out are served by the LMS (as text), not via GitHub."""
    from conftest import make_user
    make_user(content, 'stu')
    r = login('stu').get('/materials/weeks/week-01/stream-b/scripts/check-setup.sh')
    assert r.status_code == 200 and r.headers['content-type'].startswith('text/plain') and 'RESULT: PASS' in r.text
