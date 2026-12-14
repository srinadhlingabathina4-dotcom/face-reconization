"""Create users, agricultural dataset, and prediction tables."""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_index("ix_users_created_at", "users", ["created_at"])

    op.create_table(
        "agricultural_dataset",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column(
            "source",
            sa.String(length=80),
            server_default="curated-synthetic-demo",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "category IN ('Crop Disease', 'Fertilizer', 'Crop Management', "
            "'Weather', 'Soil', 'Irrigation', 'Pest Management')",
            name="ck_agricultural_dataset_category",
        ),
        sa.UniqueConstraint(
            "text", "category", name="uq_agricultural_dataset_text_category"
        ),
    )
    op.create_index(
        "ix_agricultural_dataset_category", "agricultural_dataset", ["category"]
    )

    op.create_table(
        "predictions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("input_text", sa.Text(), nullable=False),
        sa.Column("predicted_category", sa.String(length=64), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("model_name", sa.String(length=80), nullable=False),
        sa.Column("feature_weights", sa.JSON(), nullable=False),
        sa.Column("base_feature_weights", sa.JSON(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "confidence_score >= 0 AND confidence_score <= 1",
            name="ck_predictions_confidence_range",
        ),
    )
    op.create_index(
        "ix_predictions_user_created_at", "predictions", ["user_id", "created_at"]
    )
    op.create_index(
        "ix_predictions_predicted_category", "predictions", ["predicted_category"]
    )


def downgrade() -> None:
    op.drop_index("ix_predictions_predicted_category", table_name="predictions")
    op.drop_index("ix_predictions_user_created_at", table_name="predictions")
    op.drop_table("predictions")
    op.drop_index(
        "ix_agricultural_dataset_category", table_name="agricultural_dataset"
    )
    op.drop_table("agricultural_dataset")
    op.drop_index("ix_users_created_at", table_name="users")
    op.drop_table("users")
