"""add geometry columns to wilayas and communes

Revision ID: 20260319_01
Revises:
Create Date: 2026-03-19 12:00:00.000000
"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "20260319_01"
down_revision: Union[str, Sequence[str], None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("ALTER TABLE wilayas ADD COLUMN IF NOT EXISTS geom GEOMETRY(MULTIPOLYGON,4326)")
    op.execute("ALTER TABLE communes ADD COLUMN IF NOT EXISTS geom GEOMETRY(MULTIPOLYGON,4326)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_wilayas_geom ON wilayas USING GIST (geom)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_communes_geom ON communes USING GIST (geom)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS idx_communes_geom")
    op.execute("DROP INDEX IF EXISTS idx_wilayas_geom")
    op.execute("ALTER TABLE communes DROP COLUMN IF EXISTS geom")
    op.execute("ALTER TABLE wilayas DROP COLUMN IF EXISTS geom")
