"""add Razorpay payment fields and webhook idempotency"""

import sqlalchemy as sa
from alembic import op


revision = "20260715_0003"
down_revision = "20260715_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("wallet_transactions", sa.Column("razorpay_order_id", sa.String(64), nullable=True))
    op.add_column("wallet_transactions", sa.Column("razorpay_payment_id", sa.String(64), nullable=True))
    op.add_column("wallet_transactions", sa.Column("razorpay_signature", sa.String(128), nullable=True))
    op.create_index(
        "ix_wallet_transactions_razorpay_order_id",
        "wallet_transactions",
        ["razorpay_order_id"],
        unique=True,
    )
    op.create_index(
        "ix_wallet_transactions_razorpay_payment_id",
        "wallet_transactions",
        ["razorpay_payment_id"],
        unique=True,
    )
    op.create_table(
        "razorpay_webhook_events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("event_id", sa.String(128), nullable=False),
        sa.Column("event_type", sa.String(80), nullable=False),
        sa.Column("razorpay_order_id", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_razorpay_webhook_events_event_id", "razorpay_webhook_events", ["event_id"], unique=True)
    op.create_index("ix_razorpay_webhook_events_razorpay_order_id", "razorpay_webhook_events", ["razorpay_order_id"], unique=False)


def downgrade() -> None:
    op.drop_table("razorpay_webhook_events")
    op.drop_index("ix_wallet_transactions_razorpay_payment_id", table_name="wallet_transactions")
    op.drop_index("ix_wallet_transactions_razorpay_order_id", table_name="wallet_transactions")
    op.drop_column("wallet_transactions", "razorpay_signature")
    op.drop_column("wallet_transactions", "razorpay_payment_id")
    op.drop_column("wallet_transactions", "razorpay_order_id")
