"""Alembic environment configuration.

Imports ``Base`` from ``wikibase.db.tables`` so that ``autogenerate`` can
detect model changes.  The database URL is pulled from the
``WIKIBASE_DATABASE_URL`` environment variable when available, falling back
to the value in ``alembic.ini``.
"""

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

# Import the declarative Base so Alembic sees all table metadata.
from wikibase.db.tables import Base  # noqa: F401

# Alembic Config object — gives access to values in alembic.ini.
config = context.config

# Logging setup from the ini file.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata for autogenerate support.
target_metadata = Base.metadata

# Override the sqlalchemy.url with an env var if present.
_url = os.environ.get("WIKIBASE_DATABASE_URL")
if _url:
    config.set_main_option("sqlalchemy.url", _url)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    Generates SQL scripts without connecting to the database.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations against a live database."""
    connectable = create_engine(
        config.get_main_option("sqlalchemy.url"),
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
