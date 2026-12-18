"""LMS 2.3: team invitations carry a message, an expiry and their email delivery state; guided-tour progress per user and
tour; the previous sign-in time (for "since your last visit"). Adds columns and one table only.

Revision ID: 0008
Revises: 0007
"""
import sqlalchemy as sa
from alembic import op

revision = '0008'
down_revision = '0007'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('team_invites', sa.Column('message', sa.String(500)))
    op.add_column('team_invites', sa.Column('expires_at', sa.DateTime(timezone=True)))
    op.add_column('team_invites', sa.Column('email_status', sa.String(10), nullable=False, server_default='none'))
    op.add_column('team_invites', sa.Column('email_attempts', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('team_invites', sa.Column('email_error', sa.String(300)))
    op.add_column('team_invites', sa.Column('email_at', sa.DateTime(timezone=True)))
    op.add_column('team_invites', sa.Column('share_email', sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column('users', sa.Column('prev_login_at', sa.DateTime(timezone=True)))
    op.create_table('tour_progress',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
                    sa.Column('tour', sa.String(20), nullable=False),
                    sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
                    sa.Column('step', sa.Integer(), nullable=False, server_default='0'),
                    sa.Column('status', sa.String(10), nullable=False, server_default='started'),
                    sa.Column('started_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.Column('completed_at', sa.DateTime(timezone=True)),
                    sa.Column('skipped_at', sa.DateTime(timezone=True)),
                    sa.UniqueConstraint('user_id', 'tour', name='uq_tour_progress_user_tour'))


def downgrade():
    op.drop_table('tour_progress')
    op.drop_column('users', 'prev_login_at')
    for c in ('share_email', 'email_at', 'email_error', 'email_attempts', 'email_status', 'expires_at', 'message'):
        op.drop_column('team_invites', c)
