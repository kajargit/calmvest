"""user api keys, settings audit log, automatic proposals setting

Revision ID: 0011
Revises: 0010
Create Date: 2026-11-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0011"
down_revision: Union[str, Sequence[str], None] = "0010"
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
        "user_api_keys",
        sa.Column("id", sa.Integer(), nullable=False),
        _user_fk("user_api_keys"),
        sa.Column("provider", sa.String(20), nullable=False),
        sa.Column("api_key", sa.String(500), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_user_api_keys"),
        sa.UniqueConstraint("user_id", "provider", name="uq_user_api_keys_user_id_provider"),
    )

    op.create_table(
        "settings_audit_log",
        sa.Column("id", sa.Integer(), nullable=False),
        _user_fk("settings_audit_log"),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("event", sa.String(40), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_settings_audit_log"),
    )
    op.create_index("ix_settings_audit_log_user_id", "settings_audit_log", ["user_id"])

    with op.batch_alter_table("agent_settings") as batch:
        batch.add_column(sa.Column("auto_proposals", sa.Boolean(), server_default=sa.false(), nullable=False))


def downgrade() -> None:
    with op.batch_alter_table("agent_settings") as batch:
        batch.drop_column("auto_proposals")
    op.drop_table("settings_audit_log")
    op.drop_table("user_api_keys")
