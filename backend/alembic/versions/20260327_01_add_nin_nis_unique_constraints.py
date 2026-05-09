"""A-3: Add UNIQUE constraints on exploitants.nin and exploitants.nis

National census requires that each person (NIN) and each social registration (NIS)
is unique across the system. Without these constraints the same exploitant can be
registered multiple times by different agents.

NOTE: Before this migration runs, duplicate NIN/NIS values must be resolved.
The migration adds the constraints with NULLS NOT DISTINCT so that NULL values
(not-yet-provided identifiers) are allowed for multiple rows (PostgreSQL 15+).
On older PostgreSQL a partial unique index is used instead.

Revision ID: 20260327_01
Revises: 20260325_01
Create Date: 2026-03-27 17:30:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260327_01"
down_revision: Union[str, None] = "20260325_01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Use partial unique indexes (WHERE column IS NOT NULL) so that rows
    # with NULL nin/nis are excluded — only non-null values must be unique.
    # This is compatible with PostgreSQL 11+ and avoids issues with multiple
    # NULL values (which are semantically distinct from each other).

    # Unique index on nin (only when nin is provided)
    op.create_index(
        "uq_exploitants_nin_notnull",
        "exploitants",
        ["nin"],
        unique=True,
        postgresql_where=sa.text("nin IS NOT NULL"),
    )

    # Unique index on nis (only when nis is provided)
    op.create_index(
        "uq_exploitants_nis_notnull",
        "exploitants",
        ["nis"],
        unique=True,
        postgresql_where=sa.text("nis IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_exploitants_nis_notnull", table_name="exploitants")
    op.drop_index("uq_exploitants_nin_notnull", table_name="exploitants")
