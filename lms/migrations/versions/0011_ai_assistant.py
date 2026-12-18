"""LMS 2.5 (Master Prompt 05): the LMS assistant. Personal AI provider connections (keys encrypted with the server-only
AI_KEY_KEK), the administrator's approved endpoint list, usage records (never keys or prompts), the summary cache, assistant
messages, study plans, and an assessment-level AI policy. Adds tables and one defaulted column only.

Revision ID: 0011
Revises: 0010
"""
import sqlalchemy as sa
from alembic import op

revision = '0011'
down_revision = '0010'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('ai_endpoints',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('name', sa.String(80), nullable=False),
                    sa.Column('base_url', sa.String(300), nullable=False),
                    sa.Column('host', sa.String(200), nullable=False),
                    sa.Column('zero_cost_note', sa.String(300)),
                    sa.Column('active', sa.Boolean(), nullable=False, server_default=sa.true()),
                    sa.Column('approved_by', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL')),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.create_table('ai_connections',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True),
                    sa.Column('provider', sa.String(20), nullable=False),
                    sa.Column('endpoint_id', sa.Integer(), sa.ForeignKey('ai_endpoints.id', ondelete='SET NULL')),
                    sa.Column('model', sa.String(200)),
                    sa.Column('key_enc', sa.LargeBinary()),
                    sa.Column('key_hint', sa.String(20)),
                    sa.Column('language', sa.String(8), nullable=False, server_default='en'),
                    sa.Column('features', sa.JSON()),
                    sa.Column('enabled', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('strict', sa.Boolean(), nullable=False, server_default=sa.true()),
                    sa.Column('consent_at', sa.DateTime(timezone=True)),
                    sa.Column('status', sa.String(20), nullable=False, server_default='new'),
                    sa.Column('last_error', sa.String(300)),
                    sa.Column('price', sa.JSON()),
                    sa.Column('price_checked_at', sa.DateTime(timezone=True)),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.create_table('ai_usage',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
                    sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id', ondelete='CASCADE')),
                    sa.Column('provider', sa.String(20), nullable=False),
                    sa.Column('model', sa.String(200)),
                    sa.Column('feature', sa.String(30), nullable=False),
                    sa.Column('at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now(), index=True),
                    sa.Column('ok', sa.Boolean(), nullable=False, server_default=sa.false()),
                    sa.Column('outcome', sa.String(30), nullable=False),
                    sa.Column('in_tokens', sa.Integer()),
                    sa.Column('out_tokens', sa.Integer()),
                    sa.Column('cost_status', sa.String(20), nullable=False),
                    sa.Column('reported_cost', sa.String(20)),
                    sa.Column('duration_ms', sa.Integer()))
    op.create_table('ai_cache',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
                    sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id', ondelete='CASCADE')),
                    sa.Column('feature', sa.String(30), nullable=False),
                    sa.Column('version', sa.String(64), nullable=False),
                    sa.Column('payload', sa.JSON(), nullable=False),
                    sa.Column('model', sa.String(200)),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
                    sa.UniqueConstraint('user_id', 'course_id', 'feature', 'version', name='uq_ai_cache'))
    op.create_table('ai_messages',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
                    sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id', ondelete='CASCADE')),
                    sa.Column('role', sa.String(10), nullable=False),
                    sa.Column('text', sa.Text(), nullable=False),
                    sa.Column('source', sa.String(20), nullable=False, server_default='builtin'),
                    sa.Column('links', sa.JSON()),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.create_table('study_plans',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True),
                    sa.Column('availability', sa.JSON()),
                    sa.Column('session_minutes', sa.Integer(), nullable=False, server_default='45'),
                    sa.Column('plan', sa.JSON()),
                    sa.Column('done', sa.JSON()),
                    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.add_column('tasks', sa.Column('ai_policy', sa.String(20), nullable=False, server_default='course'))


def downgrade():
    op.drop_column('tasks', 'ai_policy')
    for t in ('study_plans', 'ai_messages', 'ai_cache', 'ai_usage', 'ai_connections', 'ai_endpoints'):
        op.drop_table(t)
