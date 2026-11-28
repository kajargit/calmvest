"""agent strategy

Revision ID: 0004
Revises: 0003
Create Date: 2026-11-27

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0004"
down_revision: Union[str, Sequence[str], None] = "0003"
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
        "agent_strategy",
        sa.Column("id", sa.Integer(), nullable=False),
        _user_fk("agent_strategy"),
        sa.Column("amount_per_proposal_eur", sa.Float(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_agent_strategy"),
        sa.UniqueConstraint("user_id", name="uq_agent_strategy_user_id"),
    )

    op.create_table(
        "agent_strategy_targets",
        sa.Column("id", sa.Integer(), nullable=False),
        _user_fk("agent_strategy_targets"),
        sa.Column("symbol", sa.String(12), nullable=False),
        sa.Column("target_pct", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_agent_strategy_targets"),
        sa.UniqueConstraint("user_id", "symbol", name="uq_agent_strategy_targets_user_id_symbol"),
    )
    op.create_index("ix_agent_strategy_targets_user_id", "agent_strategy_targets", ["user_id"])


def downgrade() -> None:
    op.drop_table("agent_strategy_targets")
    op.drop_table("agent_strategy")
