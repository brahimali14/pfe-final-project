from logging.config import fileConfig

from sqlalchemy import create_engine
from sqlalchemy import pool

from alembic import context
import app.models  # noqa: F401 - registers all ORM models with Base.metadata for autogenerate
from app.config.database import Base
from app.core.config import settings

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL.replace('%', '%%'))


_POSTGIS_SYSTEM_TABLES = frozenset({"spatial_ref_sys", "geometry_columns", "geography_columns"})


def include_object(object, name, type_, reflected, compare_to):  # noqa: A002
        if type_ == "table" and name not in target_metadata.tables:
                return False
        if type_ == "column" and name == "geom":
                return False
        if type_ == "index" and reflected and isinstance(name, str) and name.startswith("idx_"):
                return False
        if type_ == "index" and not reflected and isinstance(name, str) and name.startswith("ix_"):
            return False
        return True


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    url = config.get_main_option("sqlalchemy.url")
    connectable = create_engine(url, poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            include_object=include_object,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
