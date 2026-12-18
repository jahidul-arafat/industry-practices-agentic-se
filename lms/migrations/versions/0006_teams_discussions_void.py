"""LMS 2.1: void-attempt metadata, LMS-native team invitations, course discussions. Adds tables and nullable columns only.

Revision ID: 0006
Revises: 0005
"""
import sqlalchemy as sa
from alembic import op

revision = '0006'
down_revision = '0005'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('attempts', sa.Column('voided_by', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL')))
    op.add_column('attempts', sa.Column('voided_at', sa.DateTime(timezone=True)))
    op.add_column('attempts', sa.Column('void_prev_status', sa.String(12)))
    # voids made before 2.1 were all of submitted or in-progress attempts: remember which, so they can be undone
    op.execute("UPDATE attempts SET void_prev_status = CASE WHEN submitted_at IS NULL THEN 'in_progress' ELSE 'submitted' END "
               "WHERE status = 'voided'")
    op.create_table('team_invites',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('team', sa.String(60), nullable=False),
                    sa.Column('from_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE')),
                    sa.Column('to_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('kind', sa.String(8), nullable=False, server_default='invite'),
                    sa.Column('status', sa.String(10), nullable=False, server_default='pending'),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.Column('answered_at', sa.DateTime(timezone=True)))
    op.create_index('ix_team_invites_course_to', 'team_invites', ['course_id', 'to_user_id'])
    op.create_table('threads',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('author_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL')),
                    sa.Column('kind', sa.String(10), nullable=False, server_default='question'),
                    sa.Column('title', sa.String(200), nullable=False),
                    sa.Column('week', sa.Integer()),
                    sa.Column('team', sa.String(60)),
                    sa.Column('pinned', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('locked', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('hidden', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('answered', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.Column('last_post_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.create_index('ix_threads_course_id', 'threads', ['course_id'])
    op.create_index('ix_threads_created_at', 'threads', ['created_at'])
    op.create_table('posts',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('thread_id', sa.Integer(), sa.ForeignKey('threads.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('author_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL')),
                    sa.Column('body', sa.Text(), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.Column('edited_at', sa.DateTime(timezone=True)),
                    sa.Column('hidden', sa.Boolean(), nullable=False, server_default=sa.false()))
    op.create_index('ix_posts_thread_id', 'posts', ['thread_id'])


def downgrade():
    op.drop_table('posts')
    op.drop_table('threads')
    op.drop_table('team_invites')
    for c in ('void_prev_status', 'voided_at', 'voided_by'):
        op.drop_column('attempts', c)
