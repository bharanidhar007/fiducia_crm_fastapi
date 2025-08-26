from alembic import op
import sqlalchemy as sa
revision = '2025_01_01_000001'
down_revision = None
branch_labels = None
depends_on = None
def upgrade() -> None:
    op.create_table('user',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('external_id', sa.String(length=64), nullable=True, unique=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('display_name', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('member_type', sa.String(length=32), nullable=False, server_default='guest'),
    )
    op.create_index('ix_user_email', 'user', ['email'])
    op.create_table('tag',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(length=64), nullable=False, unique=True),
    )
    op.create_table('crmentry',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('user.id', ondelete='SET NULL'), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('display_name', sa.String(length=255), nullable=True),
        sa.Column('member_type', sa.String(length=32), nullable=False, server_default='guest'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
    )
    op.create_table('crm_entry_tag',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('crm_entry_id', sa.Integer(), sa.ForeignKey('crmentry.id', ondelete='CASCADE'), nullable=False),
        sa.Column('tag_id', sa.Integer(), sa.ForeignKey('tag.id', ondelete='CASCADE'), nullable=False),
        sa.UniqueConstraint('crm_entry_id', 'tag_id', name='uq_crm_entry_tag')
    )
    op.create_table('chat',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('user.id', ondelete='SET NULL'), nullable=True),
        sa.Column('crm_entry_id', sa.Integer(), sa.ForeignKey('crmentry.id', ondelete='SET NULL'), nullable=True),
        sa.Column('started_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('last_message_at', sa.DateTime(), nullable=True),
    )
    op.create_table('message',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('chat_id', sa.Integer(), sa.ForeignKey('chat.id', ondelete='CASCADE'), nullable=False),
        sa.Column('sender', sa.String(length=32), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
    )
def downgrade() -> None:
    op.drop_table('message')
    op.drop_table('chat')
    op.drop_table('crm_entry_tag')
    op.drop_table('crmentry')
    op.drop_table('tag')
    op.drop_table('user')
