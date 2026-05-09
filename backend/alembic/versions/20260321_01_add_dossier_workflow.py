"""add dossier workflow transitions table

Revision ID: 20260321_01
Revises: 20260319_02
Create Date: 2026-03-21 12:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "20260321_01"
down_revision: Union[str, Sequence[str], None] = "20260319_02"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create workflow transitions table for audit trail
    op.create_table(
        'dossier_workflow_transitions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('recensement_id', sa.Integer(), nullable=False),
        sa.Column('from_status_id', sa.Integer(), nullable=True),
        sa.Column('to_status_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['from_status_id'], ['recensement_status.id'], ),
        sa.ForeignKeyConstraint(['to_status_id'], ['recensement_status.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['recensement_id'], ['recensements.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_dossier_workflow_transitions_id'), 'dossier_workflow_transitions', ['id'])
    op.create_index(op.f('ix_dossier_workflow_transitions_recensement_id'), 'dossier_workflow_transitions', ['recensement_id'])
    op.create_index(op.f('ix_dossier_workflow_transitions_created_at'), 'dossier_workflow_transitions', ['created_at'])

    # Add timestamp columns to recensements table if they don't exist
    op.execute("""
        ALTER TABLE recensements 
        ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
    """)

    # Add description and status columns to campaigns if they don't exist
    op.execute("""
        ALTER TABLE recensement_campagne 
        ADD COLUMN IF NOT EXISTS description_fr VARCHAR(500),
        ADD COLUMN IF NOT EXISTS description_ar VARCHAR(500),
        ADD COLUMN IF NOT EXISTS statut VARCHAR(50) DEFAULT 'preparation',
        ADD COLUMN IF NOT EXISTS created_by_user_id INTEGER REFERENCES users(id),
        ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
    """)

    op.create_index(op.f('ix_recensement_campagne_annee'), 'recensement_campagne', ['annee'])
    op.create_index(op.f('ix_recensement_campagne_created_by_user_id'), 'recensement_campagne', ['created_by_user_id'])


def downgrade() -> None:
    # Drop workflow table
    op.drop_index(op.f('ix_dossier_workflow_transitions_created_at'), table_name='dossier_workflow_transitions')
    op.drop_index(op.f('ix_dossier_workflow_transitions_recensement_id'), table_name='dossier_workflow_transitions')
    op.drop_index(op.f('ix_dossier_workflow_transitions_id'), table_name='dossier_workflow_transitions')
    op.drop_table('dossier_workflow_transitions')

    # Revert campaigns changes
    op.drop_index(op.f('ix_recensement_campagne_created_by_user_id'), table_name='recensement_campagne')
    op.drop_index(op.f('ix_recensement_campagne_annee'), table_name='recensement_campagne')
    
    op.execute("""
        ALTER TABLE recensement_campagne 
        DROP COLUMN IF EXISTS updated_at,
        DROP COLUMN IF EXISTS created_at,
        DROP COLUMN IF EXISTS created_by_user_id,
        DROP COLUMN IF EXISTS statut,
        DROP COLUMN IF EXISTS description_ar,
        DROP COLUMN IF EXISTS description_fr;
    """)

    # Revert recensements changes
    op.execute("""
        ALTER TABLE recensements 
        DROP COLUMN IF EXISTS updated_at,
        DROP COLUMN IF EXISTS created_at;
    """)
