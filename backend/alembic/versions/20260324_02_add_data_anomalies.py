"""add data anomalies table for integrity monitoring

Revision ID: 20260324_02
Revises: 20260324_01
Create Date: 2026-03-24 16:30:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260324_02"
down_revision: Union[str, Sequence[str], None] = "20260324_01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "data_anomalies",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column("exploitation_id", sa.Integer(), nullable=False),
        sa.Column("anomaly_type", sa.String(length=50), nullable=False),
        sa.Column("severity", sa.String(length=10), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("detected_by", sa.String(length=50), nullable=False),
        sa.Column("supervisor_reviewed", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["exploitation_id"], ["exploitations.id"], ondelete="CASCADE"),
    )

    op.create_index("ix_data_anomalies_exploitation_id", "data_anomalies", ["exploitation_id"], unique=False)
    op.create_index("ix_data_anomalies_anomaly_type", "data_anomalies", ["anomaly_type"], unique=False)
    op.create_index("ix_data_anomalies_severity", "data_anomalies", ["severity"], unique=False)
    op.create_index("ix_data_anomalies_supervisor_reviewed", "data_anomalies", ["supervisor_reviewed"], unique=False)
    op.create_index("ix_data_anomalies_created_at", "data_anomalies", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_data_anomalies_created_at", table_name="data_anomalies")
    op.drop_index("ix_data_anomalies_supervisor_reviewed", table_name="data_anomalies")
    op.drop_index("ix_data_anomalies_severity", table_name="data_anomalies")
    op.drop_index("ix_data_anomalies_anomaly_type", table_name="data_anomalies")
    op.drop_index("ix_data_anomalies_exploitation_id", table_name="data_anomalies")
    op.drop_table("data_anomalies")
