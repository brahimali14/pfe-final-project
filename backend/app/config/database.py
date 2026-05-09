import os
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker, declarative_base
from typing import Generator
from app.core.config import settings

# M-1: Explicit connection pool settings.
# pool_size=5 × WEB_CONCURRENCY=4 workers = 20 connections max.
# pool_pre_ping avoids "server closed connection" errors after idle periods.
# pool_recycle=3600 prevents stale connections from PostgreSQL's default idle timeout.
engine = create_engine(
    settings.DATABASE_URL,
    future=True,
    connect_args={"client_encoding": "utf8"},
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_connection() -> None:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise
    except Exception as exc:
        raise SQLAlchemyError(f"Unexpected database connectivity error: {exc}") from exc

if __name__ == "__main__":
    test_connection()