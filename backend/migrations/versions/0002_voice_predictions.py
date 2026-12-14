"""Store prediction input type and class probability distribution."""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0002_voice_predictions"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("predictions") as batch:
        batch.add_column(
            sa.Column(
                "input_type",
                sa.String(length=16),
                server_default="text",
                nullable=False,
            )
        )
        batch.add_column(
            sa.Column(
                "probability_distribution",
                sa.JSON(),
                server_default=sa.text("'{}'"),
                nullable=False,
            )
        )
        batch.create_check_constraint(
            "ck_predictions_input_type",
            "input_type IN ('text', 'voice')",
        )


def downgrade() -> None:
    with op.batch_alter_table("predictions") as batch:
        batch.drop_constraint("ck_predictions_input_type", type_="check")
        batch.drop_column("probability_distribution")
        batch.drop_column("input_type")
