"""Synthetic personas for the 2.3 click-through audit (LOCAL ONLY).

Clones the local course 1 into an offering "SE-V3", gives it the team set-up the live course 1 had when the owner tested it
(open self-selection, a student-made "Team 2" with one member, an empty teacher-made "Test Team", sizes 1-6, no deadline),
and adds the personas of Master Prompt 03 section 3.3. Every account is synthetic (@example.test addresses, which cannot
receive mail). The shared password comes from SEED_PASSWORD and is never printed.

    docker compose exec -T -e SEED_PASSWORD=... -e SEED_CONFIRM_LOCAL=1 app python tools/seed_v3_synthetic.py
"""
import os
import re
import sys

from sqlalchemy import select

if os.environ.get('SEED_CONFIRM_LOCAL') != '1' or not os.environ.get('SEED_PASSWORD'):
    sys.exit('Refusing: set SEED_CONFIRM_LOCAL=1 and SEED_PASSWORD (local development database only).')
from app import config  # noqa: E402
if not any(h in (config.SITE_URL or '') for h in ('localhost', '127.0.0.1')):
    sys.exit(f'Refusing: SITE_URL is {config.SITE_URL!r}, not a local address.')

from app import courses, ctx  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.models import Course, CourseMember, User  # noqa: E402
from app.security import hash_password  # noqa: E402

PW = hash_password(os.environ['SEED_PASSWORD'])
CODE = 'SE-V3'
PEOPLE = [  # username, full name, account roles, student id
    ('v3.new', 'Nadia New', ['student'], 'V3-0001'),
    ('v3.alex', 'Alex Rahman', ['student'], 'V3-0002'),
    ('v3.jamie', 'Jamie Hossain', ['student'], 'V3-0003'),
    ('v3.sam', 'Sam Chowdhury', ['student'], 'V3-0004'),
    ('v3.jordan', 'Jordan Karim', ['student'], 'V3-0005'),
    ('v3.taylor', 'Taylor Islam', ['student'], 'V3-0006'),
    ('v3.morgan', 'Morgan Akter', ['student'], 'V3-0007'),
    ('v3.multi', 'Mita Multi', ['student'], 'V3-0008'),
    ('v3.faculty', 'Dr Farah Faculty', ['faculty'], None),
    ('v3.faculty2', 'Dr Fahim Two-Courses', ['faculty'], None),
    ('v3.admin', 'Ayesha Admin', ['admin'], None),
    ('v3.mixed', 'Rafi Mixed-Role', ['student', 'faculty'], 'V3-0009'),
] + [(f'v3.s{i:02d}', f'Student {i:02d} Synthetic', ['student'], f'V3-1{i:03d}') for i in range(1, 31)]


def user(db, username, name, roles, sid):
    u = db.scalar(select(User).where(User.username == username))
    if u is None:
        u = User(username=username, email=f'{username}@example.test', full_name=name, roles=roles, role=roles[0],
                 student_id_default=sid, password_hash=PW, must_change_password=False, email_verified=True)
        db.add(u)
        db.flush()
    u.password_hash, u.must_change_password, u.active = PW, False, True
    return u


def main():
    db = SessionLocal()
    src = db.get(Course, 1)
    c = db.scalar(select(Course).where(Course.code == CODE))
    if c is None:
        c = courses.clone(db, src, src.term, code=CODE, keep_faculty=False)
        c.title, c.status = 'Software Engineering (synthetic V3 audit)', 'active'
    s = dict(c.settings or {})
    s['team_rules'] = {'self_formation': True, 'min_size': 1, 'max_size': 6, 'deadline': None, 'locked': False, 'mode': 'open',
                       'allow_create': True, 'allow_invite': True, 'opens_at': None, 'show_names': False, 'locked_teams': [],
                       'roles': [], 'student_teams': ['Team 2']}
    s['teams'] = ['Team 2', 'Test Team']
    s.pop('features', None)
    c.settings = s
    db.flush()
    made = {}
    for username, name, roles, sid in PEOPLE:
        made[username] = user(db, username, name, roles, sid)
    adm = made['v3.admin']
    adm.roles, adm.role = ['admin'], 'admin'
    for username, u in made.items():
        if username in ('v3.faculty', 'v3.faculty2'):
            courses.enrol(db, u, c.id, 'faculty')
        elif username == 'v3.mixed':
            courses.enrol(db, u, c.id, 'faculty')
            courses.enrol(db, u, 2, 'student')
        elif username != 'v3.admin':
            courses.enrol(db, u, c.id, 'student', team='Team 2' if username == 'v3.jordan' else None)
    # every run starts from the same state: no invitations, notifications or tour progress, personas back to their teams
    from app.models import Notification, TeamInvite, TourProgress
    ids = [u.id for u in made.values()]
    db.query(TeamInvite).filter(TeamInvite.course_id == c.id).delete()
    db.query(Notification).filter(Notification.user_id.in_(ids)).delete(synchronize_session=False)
    db.query(TourProgress).filter(TourProgress.user_id.in_(ids)).delete(synchronize_session=False)
    for username, u in made.items():
        if not re.fullmatch(r'v3\.s\d\d', username):
            for m in db.scalars(select(CourseMember).where(CourseMember.course_id == c.id, CourseMember.user_id == u.id, CourseMember.role == 'student')):
                m.team = 'Team 2' if username == 'v3.jordan' else None
    courses.enrol(db, made['v3.faculty2'], 2, 'faculty')
    courses.enrol(db, made['v3.multi'], 2, 'student')
    # a large class: 30 more students, 18 of them already in six teacher-made teams of 3
    s = dict(c.settings)
    for i in range(1, 31):
        team = f'Group {((i - 1) // 3) + 1:02d}' if i <= 18 else None
        m = db.scalar(select(CourseMember).where(CourseMember.course_id == c.id, CourseMember.user_id == made[f'v3.s{i:02d}'].id,
                                                 CourseMember.role == 'student'))
        m.team = team
        if team and team not in s['teams']:
            s['teams'] = s['teams'] + [team]
    c.settings = s
    adm.roles, adm.role = ['admin'], 'admin'
    # some real-looking work so homes, timeline and analytics have something to show (all synthetic)
    from datetime import timedelta
    from app.models import Announcement, Feedback, Submission, Task, now
    for t in db.scalars(select(Task).where(Task.course_id == c.id)):
        db.delete(t)
    db.query(Announcement).filter(Announcement.course_id == c.id).delete()
    db.query(Feedback).filter(Feedback.course_id == c.id).delete()
    db.flush()
    fac = made['v3.faculty']
    t1 = Task(course_id=c.id, title='Week 1 problem statement', week=1, due_at=now() - timedelta(days=1), max_points=10, category='gate1', created_by=fac.id)
    t2 = Task(course_id=c.id, title='Project proposal', week=2, due_at=now() + timedelta(days=2, hours=3), max_points=20, category='gate2', created_by=fac.id)
    t3 = Task(course_id=c.id, title='Architecture sketch', week=3, due_at=now() + timedelta(days=9), max_points=20, category='gate2', created_by=fac.id)
    db.add_all([t1, t2, t3])
    db.flush()
    for who, late, grade in (('v3.jordan', False, 8), ('v3.jamie', True, None), ('v3.s01', False, 9), ('v3.s02', False, 6)):
        db.add(Submission(task_id=t1.id, user_id=made[who].id, text='Synthetic submission text.', is_late=late,
                          grade=grade, graded_at=now() if grade is not None else None, graded_by=fac.id if grade is not None else None,
                          feedback='Clear problem statement; tighten the scope.' if grade is not None else None))
    from app.models import FormTemplate
    if not db.scalar(select(FormTemplate.id).where(FormTemplate.course_id == c.id).limit(1)):
        for ft in db.scalars(select(FormTemplate).where(FormTemplate.course_id == 1, FormTemplate.active.is_(True))):
            db.add(FormTemplate(course_id=c.id, kind=ft.kind, title=ft.title, intro=ft.intro, owner=ft.owner, questions=ft.questions,
                                weeks=ft.weeks, due_at=ft.due_at, due_days=ft.due_days, visibility=ft.visibility, graded=ft.graded,
                                max_points=ft.max_points, active=True))
    db.add(Feedback(course_id=c.id, student_id=made['v3.jordan'].id, author_id=fac.id, week=1, text='Good start on the problem statement. Next: one measurable goal.'))
    db.add(Announcement(course_id=c.id, title='Project teams: please form them this week', body='Choose or create a team from your Home page.', created_by=fac.id))
    db.commit()
    print(f'course {c.id} {c.code}: {len(PEOPLE)} synthetic accounts ready')


main()
