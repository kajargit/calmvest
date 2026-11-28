"""agent proposal and order currencies

Revision ID: 0008
Revises: 0007
Create Date: 2026-11-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0008"
down_revision: Union[str, Sequence[str], None] = "0007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

LEGACY_CURRENCY = "USD"


def _rewrite_skipped(change) -> None:
    proposals = sa.table("agent_proposals", sa.column("id", sa.Integer()), sa.column("skipped", sa.JSON()))
    connection = op.get_bind()
    for row in connection.execute(sa.select(proposals.c.id, proposals.c.skipped)).all():
        skipped = [change(entry) for entry in row.skipped]
        connection.execute(proposals.update().where(proposals.c.id == row.id).values(skipped=skipped))


def upgrade() -> None:
    with op.batch_alter_table("agent_proposals") as batch:
        batch.alter_column("eur_per_usd", new_column_name="fx_to_eur")
        batch.add_column(sa.Column("currency", sa.String(3), nullable=True))
    op.execute(f"UPDATE agent_proposals SET currency = '{LEGACY_CURRENCY}' WHERE symbol IS NOT NULL")
    _rewrite_skipped(lambda entry: {**entry, "currency": LEGACY_CURRENCY})

    with op.batch_alter_table("agent_orders") as batch:
        batch.alter_column("eur_per_usd", new_column_name="fx_to_eur")
        batch.add_column(sa.Column("currency", sa.String(3), nullable=True))
    op.execute(f"UPDATE agent_orders SET currency = '{LEGACY_CURRENCY}'")
    with op.batch_alter_table("agent_orders") as batch:
        batch.alter_column("currency", existing_type=sa.String(3), nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("agent_orders") as batch:
        batch.drop_column("currency")
        batch.alter_column("fx_to_eur", new_column_name="eur_per_usd")
    _rewrite_skipped(lambda entry: {k: v for k, v in entry.items() if k != "currency"})
    with op.batch_alter_table("agent_proposals") as batch:
        batch.drop_column("currency")
        batch.alter_column("fx_to_eur", new_column_name="eur_per_usd")
