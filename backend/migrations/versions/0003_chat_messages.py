"""Add persisted chatbot messages."""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0003_chat_messages"
down_revision = "0002_voice_predictions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "chat_messages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "input_type",
            sa.String(length=16),
            server_default="text",
            nullable=False,
        ),
        sa.Column("language", sa.String(length=16), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "role IN ('user', 'assistant')",
            name="ck_chat_messages_role",
        ),
        sa.CheckConstraint(
            "input_type IN ('text', 'voice')",
            name="ck_chat_messages_input_type",
        ),
    )
    op.create_index(
        "ix_chat_messages_user_created_at",
        "chat_messages",
        ["user_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_chat_messages_user_created_at", table_name="chat_messages")
    op.drop_table("chat_messages")
