"""add created_by_user_id ownership columns

Revision ID: 20260319_02
Revises: 20260319_01
Create Date: 2026-03-19 18:10:00.000000
"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "20260319_02"
down_revision: Union[str, Sequence[str], None] = "20260319_01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE exploitants "
        "ADD COLUMN IF NOT EXISTS created_by_user_id INT "
        "REFERENCES users(id)"
    )
    op.execute(
        "ALTER TABLE exploitations "
        "ADD COLUMN IF NOT EXISTS created_by_user_id INT "
        "REFERENCES users(id)"
    )
    op.execute(
        "ALTER TABLE blocks "
        "ADD COLUMN IF NOT EXISTS created_by_user_id INT "
        "REFERENCES users(id)"
    )

    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_exploitants_created_by_user_id "
        "ON exploitants(created_by_user_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_exploitations_created_by_user_id "
        "ON exploitations(created_by_user_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_blocks_created_by_user_id "
        "ON blocks(created_by_user_id)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS idx_blocks_created_by_user_id")
    op.execute("DROP INDEX IF EXISTS idx_exploitations_created_by_user_id")
    op.execute("DROP INDEX IF EXISTS idx_exploitants_created_by_user_id")

    op.execute("ALTER TABLE blocks DROP COLUMN IF EXISTS created_by_user_id")
    op.execute("ALTER TABLE exploitations DROP COLUMN IF EXISTS created_by_user_id")
    op.execute("ALTER TABLE exploitants DROP COLUMN IF EXISTS created_by_user_id")
