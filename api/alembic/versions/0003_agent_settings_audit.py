"""agent settings and audit log

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-27

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003"
down_revision: Union[str, Sequence[str], None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _user_fk(table: str) -> sa.Column:
    return sa.Column(
        "user_id",
        sa.Integer(),
        sa.ForeignKey("users.id", ondelete="CASCADE", name=f"fk_{table}_user_id_users"),
        nullable=False,
    )


def upgrade() -> None:
    op.create_table(
        "agent_settings",
        sa.Column("id", sa.Integer(), nullable=False),
        _user_fk("agent_settings"),
        sa.Column("budget_total_eur", sa.Float(), nullable=False),
        sa.Column("monthly_max_eur", sa.Float(), nullable=False),
        sa.Column("trade_max_eur", sa.Float(), nullable=False),
        sa.Column("max_position_pct", sa.Float(), nullable=False),
        sa.Column("max_trades_per_day", sa.Integer(), nullable=False),
        sa.Column("max_price_deviation_pct", sa.Float(), nullable=False),
        sa.Column("kill_switch", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_agent_settings"),
        sa.UniqueConstraint("user_id", name="uq_agent_settings_user_id"),
    )

    op.create_table(
        "agent_audit_log",
        sa.Column("id", sa.Integer(), nullable=False),
        _user_fk("agent_audit_log"),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("event", sa.String(40), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_agent_audit_log"),
    )
    op.create_index("ix_agent_audit_log_user_id", "agent_audit_log", ["user_id"])


def downgrade() -> None:
    op.drop_table("agent_audit_log")
    op.drop_table("agent_settings")
