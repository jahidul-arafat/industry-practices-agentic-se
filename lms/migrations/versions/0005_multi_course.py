"""LMS 2.0: terms, courses and course memberships. The existing course becomes course 1 with no data loss.

Revision ID: 0005
Revises: 0004
"""
import json
import secrets
import string

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None

COURSE_KEYS = ('weights', 'weights_locked', 'digest', 'semester', 'weeks', 'calendar', 'teams')
SCOPED = ('quizzes', 'tasks', 'feedback', 'audit_log', 'announcements', 'ai_jobs', 'archives')


def _code():
    return ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))


def upgrade():
    op.create_table('terms',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('name', sa.String(60), nullable=False, unique=True),
                    sa.Column('start', sa.Date()), sa.Column('end', sa.Date()),
                    sa.Column('position', sa.Integer(), nullable=False, server_default='0'),
                    sa.Column('archived', sa.Boolean(), nullable=False, server_default=sa.false()))
    op.create_table('courses',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('code', sa.String(40), nullable=False),
                    sa.Column('title', sa.String(200), nullable=False),
                    sa.Column('department', sa.String(120)), sa.Column('institution', sa.String(120)),
                    sa.Column('term_id', sa.Integer(), sa.ForeignKey('terms.id'), nullable=False),
                    sa.Column('status', sa.String(10), nullable=False, server_default='active'),
                    sa.Column('join_code', sa.String(16), unique=True),
                    sa.Column('settings', sa.JSON()), sa.Column('branding', sa.JSON()),
                    sa.Column('cloned_from', sa.Integer(), sa.ForeignKey('courses.id', ondelete='SET NULL')),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.UniqueConstraint('code', 'term_id', name='uq_course_code_term'))
    op.create_table('course_members',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('role', sa.String(10), nullable=False),
                    sa.Column('student_id', sa.String(40)), sa.Column('team', sa.String(60)), sa.Column('section', sa.String(60)),
                    sa.Column('active', sa.Boolean(), nullable=False, server_default=sa.true()),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.UniqueConstraint('course_id', 'user_id', 'role', name='uq_member_course_user_role'))
    op.create_index('ix_course_members_course_id', 'course_members', ['course_id'])
    op.create_index('ix_course_members_user_id', 'course_members', ['user_id'])
    for t in SCOPED:
        op.add_column(t, sa.Column('course_id', sa.Integer(), nullable=True))
    op.add_column('quizzes', sa.Column('source', sa.String(10), nullable=False, server_default='repo'))

    # ---- course 1 from the single-course settings ----
    bind = op.get_bind()
    rows = {k: v for k, v in bind.execute(sa.text('SELECT key, value FROM settings'))}

    def val(key, default=None):
        v = rows.get(key)
        if isinstance(v, str):
            try:
                v = json.loads(v)
            except ValueError:
                pass
        return default if v is None else v

    course = val('course', {}) or {}
    sem = val('semester', {}) or {}
    term_name = (course.get('semester_label') or '2026-27')[:60]
    term_id = bind.execute(sa.text('INSERT INTO terms (name, start, "end", position, archived) VALUES (:n, :s, :e, 1, false) RETURNING id'),
                           {'n': term_name, 's': sem.get('start'), 'e': sem.get('end')}).scalar()
    csettings = {k: val(k) for k in COURSE_KEYS if val(k) is not None}
    csettings['partner'] = course.get('partner') or 'Orangebd'
    # course 1's daily digest keeps going to Shamim only (the 1.x default)
    csettings.setdefault('digest', {'time': '08:00', 'recipients': ['shamim@orangebd.com'], 'enabled': True, 'last_sent': None})
    csettings['sync_repo'] = True          # the private assessments repo and practice set 1 feed this course
    csettings['signup_default'] = True     # sign-ups without a join code join this course
    dept = course.get('department') or 'Department of CSE, MBSTU'
    course_id = bind.execute(sa.text(
        'INSERT INTO courses (code, title, department, institution, term_id, status, join_code, settings, branding) '
        'VALUES (:code, :title, :dept, :inst, :term, \'active\', :jc, CAST(:settings AS json), CAST(:branding AS json)) RETURNING id'),
        {'code': (course.get('code') or 'CSE-AgenticSE')[:40], 'title': (course.get('name') or 'Industry Practices in Agentic Software Engineering')[:200],
         'dept': dept[:120], 'inst': 'Mawlana Bhashani Science and Technology University (MBSTU)', 'term': term_id, 'jc': _code(),
         'settings': json.dumps(csettings), 'branding': json.dumps({'logos': ['mbstu-logo.png', 'orangebd-logo.png']})}).scalar()
    for t in SCOPED:
        bind.execute(sa.text(f'UPDATE {t} SET course_id = :c WHERE course_id IS NULL'), {'c': course_id})

    # memberships from the global roles: a student record, faculty and TAs all belong to course 1
    for uid, roles, sid, team, section in bind.execute(sa.text('SELECT id, roles, student_id, team, section FROM users')):
        for role in ('faculty', 'ta', 'student'):
            if role in (roles or []):
                bind.execute(sa.text('INSERT INTO course_members (course_id, user_id, role, student_id, team, section, active) '
                                     'VALUES (:c, :u, :r, :sid, :team, :sec, true)'),
                             {'c': course_id, 'u': uid, 'r': role, 'sid': sid if role == 'student' else None,
                              'team': team if role == 'student' else None, 'sec': section if role == 'student' else None})

    for t in ('quizzes', 'tasks', 'announcements'):
        op.alter_column(t, 'course_id', nullable=False)
    fk = {'quizzes': 'CASCADE', 'tasks': 'CASCADE', 'announcements': 'CASCADE', 'feedback': 'CASCADE', 'ai_jobs': 'CASCADE',
          'audit_log': 'SET NULL', 'archives': 'SET NULL'}
    for t, ondelete in fk.items():
        op.create_foreign_key(f'fk_{t}_course', t, 'courses', ['course_id'], ['id'], ondelete=ondelete)
        if t != 'archives':
            op.create_index(f'ix_{t}_course_id', t, ['course_id'])
    op.drop_constraint('quizzes_key_key', 'quizzes', type_='unique')
    op.create_unique_constraint('uq_quiz_course_key', 'quizzes', ['course_id', 'key'])
    bind.execute(sa.text("INSERT INTO audit_log (at, action, target, detail, ip, course_id) VALUES (now(), 'migration_multi_course', :t, "
                         "CAST(:d AS json), 'migration', :c)"),
                 {'t': f'course:{course_id}', 'c': course_id,
                  'd': json.dumps({'term': term_name, 'members': bind.execute(sa.text('SELECT count(*) FROM course_members')).scalar()})})


def downgrade():
    op.drop_constraint('uq_quiz_course_key', 'quizzes', type_='unique')
    op.create_unique_constraint('quizzes_key_key', 'quizzes', ['key'])
    for t in SCOPED:
        op.drop_constraint(f'fk_{t}_course', t, type_='foreignkey')
        if t != 'archives':
            op.drop_index(f'ix_{t}_course_id', table_name=t)
        op.drop_column(t, 'course_id')
    op.drop_column('quizzes', 'source')
    op.drop_table('course_members')
    op.drop_table('courses')
    op.drop_table('terms')
