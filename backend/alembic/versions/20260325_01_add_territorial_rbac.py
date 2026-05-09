"""add territorial RBAC tables: user_territories, user_permissions, campagne_territories

Revision ID: 20260325_01
Revises: 20260324_02
Create Date: 2026-03-25 10:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260325_01"
down_revision: Union[str, None] = "20260324_02"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ------------------------------------------------------------------
    # user_territories — many-to-many: user ↔ (wilaya | commune)
    # ------------------------------------------------------------------
    op.create_table(
        "user_territories",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer,
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("scope_type", sa.String(20), nullable=False),
        sa.Column(
            "wilaya_id",
            sa.Integer,
            sa.ForeignKey("wilayas.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column(
            "commune_id",
            sa.Integer,
            sa.ForeignKey("communes.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.CheckConstraint(
            "(scope_type = 'wilaya' AND wilaya_id IS NOT NULL AND commune_id IS NULL) OR "
            "(scope_type = 'commune' AND commune_id IS NOT NULL)",
            name="chk_user_territory_scope_coherence",
        ),
    )
    op.create_index("ix_user_territories_user_id", "user_territories", ["user_id"])
    op.create_index(
        "ix_user_territories_wilaya_id", "user_territories", ["wilaya_id"]
    )
    op.create_index(
        "ix_user_territories_commune_id", "user_territories", ["commune_id"]
    )

    # ------------------------------------------------------------------
    # user_permissions — one row per user, additive permissions
    # ------------------------------------------------------------------
    op.create_table(
        "user_permissions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer,
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("can_export", sa.Boolean, default=False, nullable=False),
        sa.Column(
            "can_view_statistics", sa.Boolean, default=False, nullable=False
        ),
        sa.Column("max_dossiers_per_day", sa.Integer, nullable=True),
        sa.Column("campaign_ids", sa.JSON, nullable=True),
    )
    op.create_index("ix_user_permissions_user_id", "user_permissions", ["user_id"])

    # ------------------------------------------------------------------
    # campagne_territories — links campaigns to specific wilayas
    # ------------------------------------------------------------------
    op.create_table(
        "campagne_territories",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "campagne_id",
            sa.Integer,
            sa.ForeignKey("recensement_campagne.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "wilaya_id",
            sa.Integer,
            sa.ForeignKey("wilayas.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.UniqueConstraint("campagne_id", "wilaya_id", name="uq_campagne_wilaya"),
    )
    op.create_index(
        "ix_campagne_territories_campagne_id",
        "campagne_territories",
        ["campagne_id"],
    )


def downgrade() -> None:
    op.drop_table("campagne_territories")
    op.drop_table("user_permissions")
    op.drop_table("user_territories")
