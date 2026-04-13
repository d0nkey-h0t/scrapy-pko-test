"""create bankruptcy_records

Revision ID: 0001_create_bankruptcy_records
Revises: 
Create Date: 2026-04-08 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0001_create_bankruptcy_records'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'bankruptcy_records',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('inn', sa.String(length=20), nullable=False),
        sa.Column('case_number', sa.Text(), nullable=True),
        sa.Column('publish_date', sa.TIMESTAMP(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True)
    )
    # уникальный индекс для upsert
    op.create_index('ux_inn', 'bankruptcy_records', ['inn'], unique=True)

def downgrade():
    op.drop_index('ux_inn', table_name='bankruptcy_records')
    op.drop_table('bankruptcy_records')
