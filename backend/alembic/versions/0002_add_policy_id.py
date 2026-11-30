"""Ajoute policy_id à users pour lier les assurés à leur contrat"""
import sqlalchemy as sa
from alembic import op

revision, down_revision = "0002", "0001"


def upgrade():
    op.add_column("users", sa.Column("policy_id", sa.String(64), nullable=True))


def downgrade():
    op.drop_column("users", "policy_id")
