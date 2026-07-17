"""initial schema"""
import sqlalchemy as sa
from alembic import op

revision = "20260712_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("users", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("email", sa.String(320), nullable=False), sa.Column("username", sa.String(30), nullable=False), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_username", "users", ["username"], unique=True)
    game_status = sa.Enum("waiting", "in_progress", "completed", name="gamestatus")

    op.create_table("games", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("name", sa.String(80), nullable=False), sa.Column("host_id", sa.Uuid(), nullable=False), sa.Column("status", game_status, nullable=False), sa.Column("max_players", sa.Integer(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False), sa.ForeignKeyConstraint(["host_id"], ["users.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_games_host_id", "games", ["host_id"], unique=False)
    op.create_index("ix_games_status", "games", ["status"], unique=False)


def downgrade() -> None:
    op.drop_table("games")
    op.drop_table("users")

