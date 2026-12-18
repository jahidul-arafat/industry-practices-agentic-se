"""LMS 2.4: an isolated, resettable demonstration environment (demo_envs), owned by explicit ids on its root records
(users, courses, terms) and its own tables (demo_mail, demo_snapshots); provisional marks for teaching assistants.
Adds tables and nullable columns only.

Revision ID: 0009
Revises: 0008
"""
import sqlalchemy as sa
from alembic import op

revision = '0009'
down_revision = '0008'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('demo_envs',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('code', sa.String(40), nullable=False, unique=True),
                    sa.Column('name', sa.String(200), nullable=False),
                    sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
                    sa.Column('stage', sa.String(10), nullable=False, server_default='w06'),
                    sa.Column('anchor_at', sa.DateTime(timezone=True)),
                    sa.Column('status', sa.String(10), nullable=False, server_default='active'),
                    sa.Column('generated_at', sa.DateTime(timezone=True)),
                    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()))
    for t in ('users', 'courses', 'terms'):
        op.add_column(t, sa.Column('demo_env_id', sa.Integer(), sa.ForeignKey('demo_envs.id', ondelete='RESTRICT'), index=True))
    op.create_table('demo_mail',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('demo_env_id', sa.Integer(), sa.ForeignKey('demo_envs.id', ondelete='CASCADE'), nullable=False, index=True),
                    sa.Column('to_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE')),
                    sa.Column('to_addr', sa.String(200), nullable=False),
                    sa.Column('from_name', sa.String(200)),
                    sa.Column('subject', sa.String(300), nullable=False),
                    sa.Column('text', sa.Text(), nullable=False),
                    sa.Column('template', sa.String(40)),
                    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
                    sa.Column('read_at', sa.DateTime(timezone=True)))
    op.create_table('demo_snapshots',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('demo_env_id', sa.Integer(), sa.ForeignKey('demo_envs.id', ondelete='CASCADE'), nullable=False, index=True),
                    sa.Column('name', sa.String(120), nullable=False),
                    sa.Column('stage', sa.String(10)),
                    sa.Column('rows', sa.Integer()),
                    sa.Column('size', sa.Integer()),
                    sa.Column('data', sa.LargeBinary(), nullable=False),
                    sa.Column('created_by', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL')),
                    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.add_column('submissions', sa.Column('prov_grade', sa.Float()))
    op.add_column('submissions', sa.Column('prov_feedback', sa.Text()))
    op.add_column('submissions', sa.Column('prov_by', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL')))
    op.add_column('submissions', sa.Column('prov_at', sa.DateTime(timezone=True)))


def downgrade():
    for c in ('prov_at', 'prov_by', 'prov_feedback', 'prov_grade'):
        op.drop_column('submissions', c)
    op.drop_table('demo_snapshots')
    op.drop_table('demo_mail')
    for t in ('terms', 'courses', 'users'):
        op.drop_column(t, 'demo_env_id')
    op.drop_table('demo_envs')
