"""LMS 2.2 team workspace: meetings (agenda, attendance, minutes, action items) and team tasks. Synthetic accounts only."""
import re

import pytest

import app.ctx
import app.settings
from app.models import AuditLog, CourseMember, Meeting, TeamTask
from conftest import make_user


def flashes(r):
    return ' '.join(re.findall(r'class="flash \w+">(.*?)</div>', r.text))


@pytest.fixture
def team(db, login):
    a = make_user(db, 'ann', team='Alpha')
    b = make_user(db, 'bob', team='Alpha')
    c = make_user(db, 'cat', team='Beta')
    make_user(db, 'teach', role='faculty')
    return db, a, b, c, login('ann'), login('bob')


def schedule(s, title='Sprint planning', **extra):
    s.get('/team/meetings')
    r = s.post('/team/meetings', dict({'title': title, 'starts_at': '2026-12-20T10:00', 'duration': '30', 'mode': 'online',
                                        'location': 'https://meet.example/x', 'agenda': '1. Backlog\n2. Risks'}, **extra))
    assert r.status_code == 303, r.text[:300]
    return int(r.headers['location'].rsplit('/', 1)[1])


def minutes_form(mid, version, a, b, items, submit=False, summary='We planned the sprint.'):
    data = {'version': str(version), 'att': [f'{a.id}:present', f'{b.id}:apology'], 'summary': summary, 'decisions': 'Use FastAPI',
            'issues': '', 'next_meeting': 'Friday', 'item_id': [i[0] for i in items], 'item_title': [i[1] for i in items],
            'item_assignee': [i[2] for i in items], 'item_due': [i[3] for i in items]}
    if submit:
        data['submit'] = '1'
    return data


def test_meeting_minutes_action_items_become_tasks_once(team):
    db, a, b, c, sa, sb = team
    mid = schedule(sa, facilitator=str(a.id), recorder=str(b.id))
    page = sa.get(f'/team/meetings/{mid}').text
    assert 'Sprint planning' in page and 'Backlog' in page and 'name="version" value="0"' in page
    items = [('', 'Write the API spec', str(a.id), '2026-12-24'), ('', 'Set up CI', str(b.id), ''), ('', '', '', '')]
    r = sa.post(f'/team/meetings/{mid}/minutes', minutes_form(mid, 0, a, b, items), follow_redirects=True)
    assert '2 action items added' in flashes(r)
    db.expire_all()
    m = db.get(Meeting, mid)
    assert m.attendance == {str(a.id): 'present', str(b.id): 'apology'} and m.minutes['summary'] == 'We planned the sprint.'
    assert m.minutes_status == 'draft' and m.status == 'held' and m.version == 1
    tasks = db.query(TeamTask).filter_by(meeting_id=mid).order_by(TeamTask.id).all()
    assert [t.title for t in tasks] == ['Write the API spec', 'Set up CI'] and tasks[0].assignee_id == a.id and tasks[0].due_at
    assert all(t.team == 'Alpha' and t.course_id == 1 for t in tasks)
    # the page now carries the task ids; saving again updates them instead of adding new ones
    page = sb.get(f'/team/meetings/{mid}').text
    ids = re.findall(r'name="item_id" value="(\d*)"', page)
    assert ids[:2] == [str(tasks[0].id), str(tasks[1].id)] and len(ids) == 10
    items = [(ids[0], 'Write the API spec v2', str(a.id), '2026-12-24'), (ids[1], 'Set up CI', str(b.id), '')]
    r = sb.post(f'/team/meetings/{mid}/minutes', minutes_form(mid, 1, a, b, items), follow_redirects=True)
    assert 'added' not in flashes(r)
    db.expire_all()
    tasks = db.query(TeamTask).filter_by(meeting_id=mid).order_by(TeamTask.id).all()
    assert len(tasks) == 2 and tasks[0].title == 'Write the API spec v2'
    assert db.query(AuditLog).filter_by(action='team_task_create').count() == 2
    assert db.query(AuditLog).filter_by(action='minutes_save').count() == 2 and db.query(AuditLog).filter_by(action='meeting_create').count() == 1
    # tasks page shows them; "mine" filters
    assert 'Write the API spec v2' in sa.get('/team/tasks').text
    mine = sb.get('/team/tasks?mine=1').text
    assert 'Set up CI' in mine and 'Write the API spec v2' not in mine


def test_submit_makes_minutes_read_only(team):
    db, a, b, c, sa, sb = team
    mid = schedule(sa)
    sa.get(f'/team/meetings/{mid}')
    r = sa.post(f'/team/meetings/{mid}/minutes', minutes_form(mid, 0, a, b, [], submit=True, summary=''), follow_redirects=True)
    assert 'summary' in flashes(r)
    db.expire_all()
    assert db.get(Meeting, mid).minutes_status == 'none'
    r = sa.post(f'/team/meetings/{mid}/minutes', minutes_form(mid, 0, a, b, [('', 'Demo', '', '')], submit=True), follow_redirects=True)
    assert 'submitted' in flashes(r).lower()
    page = sb.get(f'/team/meetings/{mid}').text
    assert 'read-only' in page and 'Submitted by <b>Ann</b>' in page and 'name="summary"' not in page
    r = sb.post(f'/team/meetings/{mid}/minutes', minutes_form(mid, 1, a, b, [], summary='Rewritten'), follow_redirects=True)
    assert 'can no longer be changed' in flashes(r)
    db.expire_all()
    m = db.get(Meeting, mid)
    assert m.minutes['summary'] == 'We planned the sprint.' and m.minutes_status == 'submitted' and m.minutes['submitted_by'] == a.id
    assert db.query(AuditLog).filter_by(action='minutes_submit').count() == 1
    r = sb.post(f'/team/meetings/{mid}/cancel', follow_redirects=True)
    assert 'can no longer be changed' in flashes(r)


def test_version_conflict_keeps_newer_minutes(team):
    db, a, b, c, sa, sb = team
    mid = schedule(sa)
    sa.get(f'/team/meetings/{mid}')
    sb.get(f'/team/meetings/{mid}')                                   # both load version 0
    sa.post(f'/team/meetings/{mid}/minutes', minutes_form(mid, 0, a, b, [], summary='Ann was first'))
    r = sb.post(f'/team/meetings/{mid}/minutes', minutes_form(mid, 0, a, b, [('', 'Bob item', '', '')], summary='Bob text'))
    assert r.status_code == 409
    assert 'A teammate saved newer minutes; your text is shown below so you can copy it' in flashes(r)
    assert 'Ann was first' in r.text and 'Bob text' in r.text and 'name="version" value="1"' in r.text
    db.expire_all()
    m = db.get(Meeting, mid)
    assert m.minutes['summary'] == 'Ann was first' and m.version == 1
    assert db.query(TeamTask).filter_by(meeting_id=mid).count() == 0


def test_other_team_gets_404_and_no_team_is_redirected(team, login):
    db, a, b, c, sa, sb = team
    mid = schedule(sa)
    sa.get('/team/tasks')
    sa.post('/team/tasks', {'title': 'Alpha secret', 'assignee': str(b.id), 'due': '2026-12-30'})
    tid = db.query(TeamTask).filter_by(title='Alpha secret').one().id
    sc = login('cat')
    assert sc.get(f'/team/meetings/{mid}').status_code == 404
    sc.get('/team/meetings')
    assert sc.post(f'/team/meetings/{mid}/minutes', minutes_form(mid, 0, a, b, [], summary='hijack')).status_code == 404
    assert sc.post(f'/team/meetings/{mid}/cancel').status_code == 404
    assert sc.post(f'/team/tasks/{tid}', {'status': 'done'}).status_code == 404
    assert 'Alpha secret' not in sc.get('/team/tasks').text and 'Sprint planning' not in sc.get('/team/meetings').text
    # a teammate of another team cannot be assigned
    r = sc.post('/team/tasks', {'title': 'x', 'assignee': str(a.id)}, follow_redirects=True)
    assert 'teammates' in flashes(r)
    make_user(db, 'dan')
    sd = login('dan')
    for url in ('/team/meetings', '/team/tasks', '/team/members', f'/team/meetings/{mid}'):
        r = sd.get(url, follow_redirects=False)
        assert r.status_code == 303 and r.headers['location'] == '/student/team'
    assert 'Join a team first.' in flashes(sd.get('/student/team'))


def test_tasks_status_reopen_and_roles(team, db):
    _, a, b, c, sa, sb = team
    sa.get('/team/tasks')
    sa.post('/team/tasks', {'title': 'Write tests', 'description': 'unit and e2e', 'assignee': str(b.id), 'due': '2026-12-30'})
    t = db.query(TeamTask).one()
    assert t.status == 'todo' and t.assignee_id == b.id and t.meeting_id is None
    for st in ('in_progress', 'review', 'done', 'todo'):
        sb.get('/team/tasks')
        sb.post(f'/team/tasks/{t.id}', {'status': st})
        db.expire_all()
        assert db.get(TeamTask, t.id).status == st
    r = sb.post(f'/team/tasks/{t.id}', {'status': 'bogus'}, follow_redirects=True)
    assert 'status' in flashes(r)
    sb.post(f'/team/tasks/{t.id}', {'title': 'Write more tests', 'assignee': '', 'due': ''})
    db.expire_all()
    t = db.get(TeamTask, t.id)
    assert t.title == 'Write more tests' and t.assignee_id is None and t.due_at is None and t.description == 'unit and e2e'
    assert db.query(AuditLog).filter_by(action='team_task_update').count() == 5
    # team roles: free text when the course has no list
    sa.get('/team/members')
    sa.post('/team/members/role', {'role': 'Scrum master'})
    page = sb.get('/team/members').text
    assert 'Scrum master' in page
    with app.ctx.using(1):
        r = dict(app.settings.get(db, 'team_rules'))
        r['roles'] = ['Tester', 'Developer']
        app.settings.put(db, 'team_rules', r)
        db.commit()
    res = sa.post('/team/members/role', {'role': 'Boss'}, follow_redirects=True)
    assert 'course list' in flashes(res)
    sa.post('/team/members/role', {'role': 'Tester'})
    db.expire_all()
    assert db.query(CourseMember).filter_by(user_id=a.id, role='student').one().team_role == 'Tester'


def test_teacher_summary_and_read_only_view(team, login):
    db, a, b, c, sa, sb = team
    m1 = schedule(sa, title='Kick-off')
    m2 = schedule(sa, title='Review')
    schedule(sa, title='Future one', starts_at='2027-06-01T10:00')
    sa.get(f'/team/meetings/{m1}')
    sa.post(f'/team/meetings/{m1}/minutes', minutes_form(m1, 0, a, b, [('', 'Item one', '', ''), ('', 'Item two', '', '')], submit=True))
    sa.post(f'/team/meetings/{m2}/minutes', minutes_form(m2, 0, a, b, []))        # held, minutes only a draft
    t1 = db.query(TeamTask).filter_by(title='Item one').one()
    sa.post(f'/team/tasks/{t1.id}', {'status': 'done'})
    sa.post('/team/tasks', {'title': 'Plain task'})
    t = login('teach')
    page = t.get('/teacher/meetings').text
    row = re.search(r'<tr><td>Alpha</td>(.*?)</tr>', page, re.S).group(1)
    cells = re.findall(r'<td>(.*?)</td>', row)
    # held, submitted, missing, upcoming, open action items, open tasks
    assert cells[:6] == ['2', '1', '1', '1', '1', '2'], cells
    assert '20 Dec 2026' in cells[6]
    assert re.search(r'<tr><td>Beta</td><td>0</td>', page)
    view = t.get('/teacher/meetings/Alpha').text
    assert 'Kick-off' in view and 'We planned the sprint.' in view and 'Item two' in view and 'Plain task' in view
    assert 'name="summary"' not in view
    assert t.get('/teacher/meetings/Nope').status_code == 404
    assert t.post(f'/team/meetings/{m1}/cancel').status_code in (403, 303)   # teachers do not edit team records
    db.expire_all()
    assert db.get(Meeting, m1).status == 'held'


def test_feature_off_is_404(team, login):
    db, a, b, c, sa, sb = team
    mid = schedule(sa)
    with app.ctx.using(1):
        f = dict(app.settings.get(db, 'features'))
        f['meetings'] = False
        app.settings.put(db, 'features', f)
        db.commit()
    assert sa.get('/team/meetings').status_code == 404
    assert sa.get(f'/team/meetings/{mid}').status_code == 404
    assert sa.post('/team/meetings', {'title': 'x'}).status_code == 404
    assert login('teach').get('/teacher/meetings').status_code == 404
    assert sa.get('/team/tasks').status_code == 200                       # the workspace itself stays on
    with app.ctx.using(1):
        f['workspace'], f['meetings'] = False, True
        app.settings.put(db, 'features', f)
        db.commit()
    assert sa.get('/team/tasks').status_code == 404 and sa.get('/team/members').status_code == 404
    assert sa.get('/team/meetings').status_code == 404                    # meetings need the workspace
