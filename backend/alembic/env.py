import os

import app.models  # noqa: F401
from alembic import context
from app.core.db import Base
from sqlalchemy import create_engine

target = Base.metadata
url = os.environ["DATABASE_URL"]


def run_migrations_online():
    engine = create_engine(url)
    with engine.connect() as conn:
        context.configure(connection=conn, target_metadata=target)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
