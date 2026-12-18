"""LMS 2.4: the course decisions of 18 December 2026 (docs/lms-audit/decisions-2026-12.md).

Schema (nullable or defaulted columns only):
  attempts.draft, attempts.saved_at, attempts.auto_submitted  LMS-019: answers are saved as the student works; when the time
                                                              limit runs out the attempt is submitted with what was saved
  terms.grading_until                                         LMS-042: teachers may still mark until this date (term end + 14 days)
Data, for the course whose code is CSE-AgenticSE only (decisions a-h; course settings and one inactive peer form, never marks,
attempts, people or submissions): team rules (4-5, a team of 3 only when the numbers do not divide, names hidden until
joining, formation closes Week 1 Friday 23:59), reflections due Friday 23:59, the five-question peer feedback form (inactive
until a teacher opens it), reminders on (LMS, and email only to verified addresses).

Revision ID: 0010
Revises: 0009
"""
import json

import sqlalchemy as sa
from alembic import op

revision = '0010'
down_revision = '0009'
branch_labels = None
depends_on = None

CODE = 'CSE-AgenticSE'
PEER = {'kind': 'peer', 'title': 'Peer feedback', 'scale': 5, 'anonymous': True, 'recipient_view': 'summary',
        'intro': ('Rate each teammate from 1 (rarely) to 5 (always) and write one thing they did well and one thing to improve. '
                  'Ratings never change a mark by themselves: your teacher reads them when reviewing the individual factor (0.8-1.1).'),
        'dimensions': [{'id': 'communication', 'label': 'Communication'}, {'id': 'reliability', 'label': 'Reliability'},
                       {'id': 'contribution', 'label': 'Contribution to the work'}, {'id': 'collaboration', 'label': 'Collaboration'},
                       {'id': 'respect', 'label': 'Respect'}],
        'prompts': [{'id': 'well', 'label': 'One thing they did well', 'required': True},
                    {'id': 'improve', 'label': 'One thing to improve', 'required': True}]}


def upgrade():
    op.add_column('attempts', sa.Column('draft', sa.JSON()))
    op.add_column('attempts', sa.Column('saved_at', sa.DateTime(timezone=True)))
    op.add_column('attempts', sa.Column('auto_submitted', sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column('terms', sa.Column('grading_until', sa.Date()))
    conn = op.get_bind()
    conn.execute(sa.text("UPDATE terms SET grading_until = \"end\" + 14 WHERE \"end\" IS NOT NULL AND grading_until IS NULL"))

    row = conn.execute(sa.text('SELECT id, settings FROM courses WHERE code = :c AND demo_env_id IS NULL ORDER BY id LIMIT 1'),
                       {'c': CODE}).first()
    if not row:
        return
    cid, s = row[0], dict(row[1] or {})
    feats = dict(s.get('features') or {})
    feats['reminders'] = True
    s['features'] = feats
    rem = dict(s.get('reminders') or {'team_days': 2, 'reflection_days': 1, 'feedback_days': 1})
    rem['email'] = True                  # by email as well as in the LMS; email goes only to verified addresses
    s['reminders'] = rem
    tr = dict(s.get('team_rules') or {})
    tr.update({'min_size': 4, 'max_size': 5, 'smaller_if_uneven': True, 'show_names': False,
               'deadline_rule': {'week': 1, 'weekday': 4, 'time': '23:59'}})
    s['team_rules'] = tr
    s['reflection_due'] = {'weekday': 4, 'time': '23:59'}
    conn.execute(sa.text('UPDATE courses SET settings = CAST(:s AS JSON) WHERE id = :i'), {'s': json.dumps(s), 'i': cid})
    have = conn.execute(sa.text("SELECT 1 FROM peer_forms WHERE course_id = :i AND title = :t"), {'i': cid, 't': PEER['title']}).first()
    if not have:
        conn.execute(sa.text('INSERT INTO peer_forms (course_id, kind, title, intro, dimensions, scale, prompts, anonymous, recipient_view, '
                             'released, active, created_at) VALUES (:c, :k, :t, :i, CAST(:d AS JSON), :sc, CAST(:p AS JSON), :a, :rv, false, false, now())'),
                     {'c': cid, 'k': PEER['kind'], 't': PEER['title'], 'i': PEER['intro'], 'd': json.dumps(PEER['dimensions']),
                      'sc': PEER['scale'], 'p': json.dumps(PEER['prompts']), 'a': PEER['anonymous'], 'rv': PEER['recipient_view']})


def downgrade():
    op.drop_column('terms', 'grading_until')
    op.drop_column('attempts', 'auto_submitted')
    op.drop_column('attempts', 'saved_at')
    op.drop_column('attempts', 'draft')
