"""schéma initial : users, sessions, audit_events, telegram_links"""
import sqlalchemy as sa
from alembic import op

revision, down_revision = "0001", None


def upgrade():
    op.create_table("users", sa.Column("id", sa.String(36), primary_key=True), sa.Column("username", sa.String(64), nullable=False, unique=True),
                    sa.Column("password_hash", sa.String(256), nullable=False), sa.Column("role", sa.String(32), nullable=False),
                    sa.Column("active", sa.Boolean, nullable=False, server_default=sa.true()))
    op.create_table("sessions", sa.Column("jti", sa.String(36), primary_key=True), sa.Column("user_id", sa.String(36), nullable=False, index=True),
                    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
                    sa.Column("revoked", sa.Boolean, nullable=False, server_default=sa.false()))
    op.create_table("audit_events", sa.Column("id", sa.Integer, primary_key=True, autoincrement=True), sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
                    sa.Column("user_id", sa.String(36), nullable=False, index=True), sa.Column("action", sa.String(64), nullable=False),
                    sa.Column("claim_id", sa.String(64)), sa.Column("outcome", sa.String(32), nullable=False))
    op.create_table("telegram_links", sa.Column("telegram_id", sa.String(32), primary_key=True), sa.Column("user_id", sa.String(36), nullable=False, index=True))


def downgrade():
    for t in ("telegram_links", "audit_events", "sessions", "users"):
        op.drop_table(t)
