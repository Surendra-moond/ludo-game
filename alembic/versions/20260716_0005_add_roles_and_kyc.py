"""add user roles and kyc_requests table"""
import sqlalchemy as sa
from alembic import op

revision = "20260716_0005"
down_revision = "20260715_0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── 1. Create the user_role enum type ─────────────────────────────────
    user_role_enum = sa.Enum("user", "admin", "super_admin", name="user_role")
    user_role_enum.create(op.get_bind(), checkfirst=True)
    # ── 2. Add role column to users (default "user") ──────────────────────
    op.add_column(
        "users",
        sa.Column(
            "role",
            user_role_enum,
            nullable=False,
            server_default="user",
        ),
    )
    op.create_index("ix_users_role", "users", ["role"])

    # ── 3. Backfill: existing admins (is_admin=true) → role='admin' ───────
    op.execute(
        "UPDATE users SET role = 'admin' WHERE is_admin = TRUE"
    )

    doc_type_enum = sa.Enum(
        "aadhaar", "pan", "passport", "driving_license", "voter_id",
        name="kyc_document_type",
    )
    kyc_status_enum = sa.Enum("pending", "approved", "rejected", name="kyc_status")

    # ── 5. Create kyc_requests table ──────────────────────────────────────
    op.create_table(
        "kyc_requests",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("document_type", doc_type_enum, nullable=False),
        sa.Column("document_number", sa.String(50), nullable=False),
        sa.Column("document_url", sa.String(1000), nullable=False),
        sa.Column("status", kyc_status_enum, nullable=False, server_default="pending"),
        sa.Column("reason", sa.String(500), nullable=True),
        sa.Column("reviewed_by", sa.Uuid(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["reviewed_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index("ix_kyc_requests_user_id", "kyc_requests", ["user_id"])
    op.create_index("ix_kyc_requests_status", "kyc_requests", ["status"])


def downgrade() -> None:
    op.drop_index("ix_kyc_requests_status", table_name="kyc_requests")
    op.drop_index("ix_kyc_requests_user_id", table_name="kyc_requests")
    op.drop_table("kyc_requests")
    op.drop_index("ix_users_role", table_name="users")
    op.drop_column("users", "role")
    sa.Enum(name="user_role").drop(op.get_bind(), checkfirst=True)
