"""add admin-approved withdrawals"""
import sqlalchemy as sa
from alembic import op
revision="20260715_0004"; down_revision="20260715_0003"; branch_labels=None; depends_on=None
def upgrade() -> None:
    op.add_column("users",sa.Column("is_admin",sa.Boolean(),server_default=sa.false(),nullable=False))
    state=sa.Enum("pending","approved","rejected","processing","completed","failed",name="withdrawal_status")
    op.create_table("withdrawal_policies",sa.Column("id",sa.Integer(),nullable=False),sa.Column("maximum_amount",sa.Numeric(18,2),nullable=False),sa.Column("updated_at",sa.DateTime(timezone=True),server_default=sa.text("now()"),nullable=False),sa.PrimaryKeyConstraint("id"))
    op.create_table("withdrawal_requests",sa.Column("id",sa.Uuid(),nullable=False),sa.Column("user_id",sa.Uuid(),nullable=False),sa.Column("wallet_transaction_id",sa.Uuid(),nullable=False),sa.Column("amount",sa.Numeric(18,2),nullable=False),sa.Column("status",state,nullable=False),sa.Column("reason",sa.String(500),nullable=True),sa.Column("reviewed_by",sa.Uuid(),nullable=True),sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.text("now()"),nullable=False),sa.Column("updated_at",sa.DateTime(timezone=True),server_default=sa.text("now()"),nullable=False),sa.ForeignKeyConstraint(["user_id"],["users.id"],ondelete="CASCADE"),sa.ForeignKeyConstraint(["wallet_transaction_id"],["wallet_transactions.id"],ondelete="RESTRICT"),sa.ForeignKeyConstraint(["reviewed_by"],["users.id"],ondelete="SET NULL"),sa.PrimaryKeyConstraint("id"),sa.UniqueConstraint("wallet_transaction_id"))
    op.create_index("ix_withdrawal_requests_user_id","withdrawal_requests",["user_id"]);op.create_index("ix_withdrawal_requests_status","withdrawal_requests",["status"])
def downgrade() -> None:
    op.drop_table("withdrawal_requests");op.drop_table("withdrawal_policies");op.drop_column("users","is_admin")
