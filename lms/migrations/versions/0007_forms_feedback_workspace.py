"""LMS 2.2: reflections and fillable templates (forms), peer feedback, team meetings and tasks, reminders, progress marks,
a team role on memberships. Adds tables and one nullable column only.

Revision ID: 0007
Revises: 0006
"""
import sqlalchemy as sa
from alembic import op

revision = '0007'
down_revision = '0006'
branch_labels = None
depends_on = None


def _ts(name, nullable=True, default_now=False):
    return sa.Column(name, sa.DateTime(timezone=True), nullable=nullable, server_default=sa.func.now() if default_now else None)


def _fk(name, table, ondelete='SET NULL', nullable=True, index=False):
    return sa.Column(name, sa.Integer(), sa.ForeignKey(f'{table}.id', ondelete=ondelete), nullable=nullable, index=index)


def upgrade():
    op.add_column('course_members', sa.Column('team_role', sa.String(60)))
    op.create_table('form_templates',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('course_id', 'courses', 'CASCADE', False, True),
                    sa.Column('kind', sa.String(12), nullable=False, server_default='reflection'),
                    sa.Column('title', sa.String(200), nullable=False),
                    sa.Column('intro', sa.Text(), nullable=False, server_default=''),
                    sa.Column('owner', sa.String(12), nullable=False, server_default='individual'),
                    sa.Column('questions', sa.JSON(), nullable=False),
                    sa.Column('weeks', sa.JSON()),
                    _ts('due_at'),
                    sa.Column('due_days', sa.Integer()),
                    sa.Column('visibility', sa.String(10), nullable=False, server_default='staff'),
                    sa.Column('graded', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('max_points', sa.Float()),
                    sa.Column('active', sa.Boolean(), nullable=False, server_default=sa.true()),
                    sa.Column('source', sa.String(120)),
                    _fk('created_by', 'users'),
                    _ts('created_at', False, True), _ts('updated_at', False, True))
    op.create_table('form_responses',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('template_id', 'form_templates', 'CASCADE', False, True),
                    _fk('course_id', 'courses', 'CASCADE', False, True),
                    sa.Column('week', sa.Integer(), nullable=False, server_default='0'),
                    sa.Column('owner_key', sa.String(80), nullable=False),
                    _fk('user_id', 'users', 'CASCADE'),
                    sa.Column('team', sa.String(60)),
                    sa.Column('answers', sa.JSON(), nullable=False),
                    sa.Column('status', sa.String(10), nullable=False, server_default='draft'),
                    sa.Column('version', sa.Integer(), nullable=False, server_default='0'),
                    _ts('saved_at'), _fk('saved_by', 'users'), _ts('submitted_at'), _fk('submitted_by', 'users'),
                    sa.Column('feedback', sa.Text()), _fk('feedback_by', 'users'), _ts('feedback_at'),
                    sa.Column('feedback_released', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('grade', sa.Float()),
                    sa.UniqueConstraint('template_id', 'week', 'owner_key', name='uq_form_response_owner'))
    op.create_table('form_versions',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('response_id', 'form_responses', 'CASCADE', False, True),
                    sa.Column('answers', sa.JSON(), nullable=False),
                    _ts('submitted_at', False, True), _fk('submitted_by', 'users'))
    op.create_table('peer_forms',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('course_id', 'courses', 'CASCADE', False, True),
                    sa.Column('kind', sa.String(10), nullable=False, server_default='peer'),
                    sa.Column('title', sa.String(200), nullable=False),
                    sa.Column('intro', sa.Text(), nullable=False, server_default=''),
                    sa.Column('dimensions', sa.JSON(), nullable=False),
                    sa.Column('scale', sa.Integer(), nullable=False, server_default='5'),
                    sa.Column('prompts', sa.JSON(), nullable=False),
                    sa.Column('anonymous', sa.Boolean(), nullable=False, server_default=sa.true()),
                    sa.Column('recipient_view', sa.String(10), nullable=False, server_default='summary'),
                    _ts('opens_at'), _ts('closes_at'),
                    sa.Column('week', sa.Integer()),
                    sa.Column('released', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('active', sa.Boolean(), nullable=False, server_default=sa.true()),
                    _fk('created_by', 'users'), _ts('created_at', False, True))
    op.create_table('peer_responses',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('form_id', 'peer_forms', 'CASCADE', False, True),
                    _fk('course_id', 'courses', 'CASCADE', False, True),
                    _fk('from_user_id', 'users', 'CASCADE', False),
                    _fk('to_user_id', 'users', 'CASCADE'),
                    sa.Column('to_key', sa.String(80), nullable=False),
                    sa.Column('team', sa.String(60)),
                    sa.Column('ratings', sa.JSON(), nullable=False),
                    sa.Column('comments', sa.JSON(), nullable=False),
                    sa.Column('status', sa.String(10), nullable=False, server_default='draft'),
                    _ts('saved_at'), _ts('submitted_at'),
                    sa.UniqueConstraint('form_id', 'from_user_id', 'to_key', name='uq_peer_response'))
    op.create_table('meetings',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('course_id', 'courses', 'CASCADE', False, True),
                    sa.Column('team', sa.String(60), nullable=False, index=True),
                    sa.Column('title', sa.String(200), nullable=False),
                    _ts('starts_at'), sa.Column('duration_min', sa.Integer()),
                    sa.Column('mode', sa.String(10), nullable=False, server_default='online'),
                    sa.Column('location', sa.String(300)),
                    sa.Column('agenda', sa.Text(), nullable=False, server_default=''),
                    _fk('facilitator_id', 'users'), _fk('recorder_id', 'users'),
                    sa.Column('status', sa.String(10), nullable=False, server_default='scheduled'),
                    sa.Column('attendance', sa.JSON(), nullable=False),
                    sa.Column('minutes', sa.JSON(), nullable=False),
                    sa.Column('minutes_status', sa.String(10), nullable=False, server_default='none'),
                    sa.Column('version', sa.Integer(), nullable=False, server_default='0'),
                    _fk('created_by', 'users'), _ts('created_at', False, True), _ts('updated_at', False, True))
    op.create_table('team_tasks',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('course_id', 'courses', 'CASCADE', False, True),
                    sa.Column('team', sa.String(60), nullable=False, index=True),
                    sa.Column('title', sa.String(200), nullable=False),
                    sa.Column('description', sa.Text(), nullable=False, server_default=''),
                    _fk('assignee_id', 'users'), _ts('due_at'),
                    sa.Column('status', sa.String(12), nullable=False, server_default='todo'),
                    _fk('meeting_id', 'meetings'),
                    _fk('created_by', 'users'), _ts('created_at', False, True), _ts('updated_at', False, True))
    op.create_table('notifications',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('course_id', 'courses', 'CASCADE', True, True),
                    _fk('user_id', 'users', 'CASCADE', False),
                    sa.Column('kind', sa.String(30), nullable=False),
                    sa.Column('key', sa.String(120), nullable=False),
                    sa.Column('text', sa.String(300), nullable=False),
                    sa.Column('link', sa.String(200)),
                    sa.Column('channel', sa.String(10), nullable=False, server_default='inapp'),
                    _ts('created_at', False, True), _ts('read_at'),
                    sa.UniqueConstraint('kind', 'key', 'user_id', name='uq_notification_once'))
    op.create_table('progress_marks',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    _fk('course_id', 'courses', 'CASCADE', False, True),
                    _fk('user_id', 'users', 'CASCADE', False),
                    sa.Column('key', sa.String(120), nullable=False),
                    _ts('done_at', False, True),
                    sa.UniqueConstraint('course_id', 'user_id', 'key', name='uq_progress_mark'))


def downgrade():
    for t in ('progress_marks', 'notifications', 'team_tasks', 'meetings', 'peer_responses', 'peer_forms', 'form_versions',
              'form_responses', 'form_templates'):
        op.drop_table(t)
    op.drop_column('course_members', 'team_role')
