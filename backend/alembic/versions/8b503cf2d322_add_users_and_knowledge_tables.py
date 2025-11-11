"""Add users and knowledge tables

Revision ID: 8b503cf2d322
Revises: a90b6af1ee27
Create Date: 2025-11-10 21:21:29.756219

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '8b503cf2d322'
down_revision = 'a90b6af1ee27'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 创建用户表
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('email', sa.String(length=100), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=100), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('is_superuser', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)
    
    # 创建知识表
    op.create_table(
        'knowledge',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('tags', sa.JSON(), nullable=True),
        sa.Column('source', sa.String(length=200), nullable=True),
        sa.Column('source_type', sa.String(length=50), nullable=True),
        sa.Column('embedding_id', sa.String(length=100), nullable=True),
        sa.Column('extra_data', sa.JSON(), nullable=True),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # 使用批量模式为collectors表添加外键约束
    with op.batch_alter_table('collectors') as batch_op:
        batch_op.create_foreign_key(
            'fk_collectors_user_id', 
            'users', 
            ['user_id'], 
            ['id']
        )
    
    # 使用批量模式为reminders表添加外键约束
    with op.batch_alter_table('reminders') as batch_op:
        batch_op.create_foreign_key(
            'fk_reminders_user_id', 
            'users', 
            ['user_id'], 
            ['id']
        )


def downgrade() -> None:
    # 使用批量模式删除外键约束
    with op.batch_alter_table('reminders') as batch_op:
        batch_op.drop_constraint('fk_reminders_user_id', type_='foreignkey')
    
    with op.batch_alter_table('collectors') as batch_op:
        batch_op.drop_constraint('fk_collectors_user_id', type_='foreignkey')
    
    # 删除表
    op.drop_table('knowledge')
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')