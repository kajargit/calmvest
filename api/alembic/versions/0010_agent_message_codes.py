"""agent proposal messages as codes

Revision ID: 0010
Revises: 0009
Create Date: 2026-11-28

"""
import json
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0010"
down_revision: Union[str, Sequence[str], None] = "0009"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

LEGACY = "legacy"


def _legacy(text: str) -> dict:
    return {"code": LEGACY, "params": {"text": text}}


def _text(item) -> str:
    if isinstance(item, dict):
        return item.get("params", {}).get("text") or item.get("code", "")
    return item


def upgrade() -> None:
    connection = op.get_bind()
    rows = connection.execute(sa.text("SELECT id, reason, violations FROM agent_proposals")).all()
    with op.batch_alter_table("agent_proposals") as batch:
        batch.alter_column("reason", existing_type=sa.String(500), type_=sa.JSON(), nullable=True)
    for row in rows:
        violations = json.loads(row.violations) if isinstance(row.violations, str) else row.violations
        connection.execute(
            sa.text("UPDATE agent_proposals SET reason = :reason, violations = :violations WHERE id = :id"),
            {
                "id": row.id,
                "reason": json.dumps(_legacy(row.reason)) if row.reason else None,
                "violations": json.dumps([_legacy(v) if isinstance(v, str) else v for v in violations]),
            },
        )


def downgrade() -> None:
    connection = op.get_bind()
    rows = connection.execute(sa.text("SELECT id, reason, violations FROM agent_proposals")).all()
    for row in rows:
        reason = json.loads(row.reason) if isinstance(row.reason, str) else row.reason
        violations = json.loads(row.violations) if isinstance(row.violations, str) else row.violations
        connection.execute(
            sa.text("UPDATE agent_proposals SET reason = :reason, violations = :violations WHERE id = :id"),
            {"id": row.id, "reason": _text(reason) if reason else "", "violations": json.dumps([_text(v) for v in violations])},
        )
    with op.batch_alter_table("agent_proposals") as batch:
        batch.alter_column("reason", existing_type=sa.JSON(), type_=sa.String(500), nullable=False)
