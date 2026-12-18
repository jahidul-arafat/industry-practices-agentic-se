"""LMS 2.6: indexes for the live grid's small polling queries (ai_jobs.status, demo_mail.created_at). Indexes only.

Revision ID: 0013
Revises: 0012
"""
from alembic import op

revision = '0013'
down_revision = '0012'
branch_labels = None
depends_on = None


def upgrade():
    op.create_index('ix_ai_jobs_status', 'ai_jobs', ['status'])
    op.create_index('ix_demo_mail_created_at', 'demo_mail', ['created_at'])


def downgrade():
    op.drop_index('ix_demo_mail_created_at', 'demo_mail')
    op.drop_index('ix_ai_jobs_status', 'ai_jobs')
