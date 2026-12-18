"""LMS 2.5.6: model orchestrator. A shared health record per free model, built only from real requests (no user data, no
keys): successes, failures, cool-down after a busy (429) or data-policy refusal, latency, empty replies. Existing OpenRouter
connections switch to Automatic model choice.

Revision ID: 0012
Revises: 0011
"""
import sqlalchemy as sa
from alembic import op

revision = '0012'
down_revision = '0011'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('ai_model_health',
                    sa.Column('model', sa.String(200), primary_key=True),
                    sa.Column('ok', sa.Integer(), nullable=False, server_default='0'),
                    sa.Column('fail', sa.Integer(), nullable=False, server_default='0'),
                    sa.Column('empty', sa.Integer(), nullable=False, server_default='0'),
                    sa.Column('latency_ms', sa.Integer()),
                    sa.Column('last_ok_at', sa.DateTime(timezone=True)),
                    sa.Column('last_busy_at', sa.DateTime(timezone=True)),
                    sa.Column('last_policy_at', sa.DateTime(timezone=True)),
                    sa.Column('cooldown_s', sa.Integer(), nullable=False, server_default='0'),
                    sa.Column('cooldown_until', sa.DateTime(timezone=True)),
                    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.execute("UPDATE ai_connections SET model = 'auto', status = 'connected', last_error = NULL WHERE provider = 'openrouter'")


def downgrade():
    op.drop_table('ai_model_health')
