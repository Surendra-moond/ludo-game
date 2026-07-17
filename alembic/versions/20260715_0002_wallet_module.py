"""add wallet module"""

import sqlalchemy as sa
from alembic import op


revision = "20260715_0002"
down_revision = "20260712_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    transaction_type = sa.Enum(
        "deposit",
        "withdraw",
        "game_entry",
        "winning",
        "refund",
        "bonus",
        "admin_credit",
        "admin_debit",
        name="wallet_transaction_type",
    )
    transaction_status = sa.Enum(
        "pending", "success", "failed", "cancelled", name="wallet_transaction_status"
    )

    op.create_table(
        "user_wallets",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("balance", sa.Numeric(18, 2), server_default="0", nullable=False),
        sa.Column("winning_balance", sa.Numeric(18, 2), server_default="0", nullable=False),
        sa.Column("bonus_balance", sa.Numeric(18, 2), server_default="0", nullable=False),
        sa.Column("locked_balance", sa.Numeric(18, 2), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("balance >= 0", name="ck_user_wallets_balance_non_negative"),
        sa.CheckConstraint("winning_balance >= 0", name="ck_user_wallets_winning_non_negative"),
        sa.CheckConstraint("bonus_balance >= 0", name="ck_user_wallets_bonus_non_negative"),
        sa.CheckConstraint("locked_balance >= 0", name="ck_user_wallets_locked_non_negative"),
        sa.CheckConstraint("locked_balance <= balance", name="ck_user_wallets_locked_not_over_balance"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_user_wallets_user_id", "user_wallets", ["user_id"], unique=True)
    op.create_table(
        "wallet_transactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("transaction_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("type", transaction_type, nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("status", transaction_status, nullable=False),
        sa.Column("description", sa.String(500), server_default="", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_wallet_transactions_transaction_id", "wallet_transactions", ["transaction_id"], unique=True
    )
    op.create_index("ix_wallet_transactions_user_id", "wallet_transactions", ["user_id"], unique=False)
    op.create_index("ix_wallet_transactions_type", "wallet_transactions", ["type"], unique=False)
    op.create_index("ix_wallet_transactions_status", "wallet_transactions", ["status"], unique=False)


def downgrade() -> None:
    op.drop_table("wallet_transactions")
    op.drop_table("user_wallets")

