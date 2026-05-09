"""Backup Service — pg_dump / pg_restore wrappers.

All operations are synchronous (run in FastAPI's default threadpool via
``run_in_executor`` at the router layer, so the event loop is not blocked).

Environment variables consumed (from DATABASE_URL or explicit overrides):
  PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE
  — or parsed from settings.DATABASE_URL automatically.

Backup files are stored in BACKUP_DIR (default /backups).
"""

from __future__ import annotations

import gzip
import logging
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BACKUP_DIR = Path(os.environ.get("BACKUP_DIR", "/backups"))
MAX_BACKUP_SIZE_BYTES = 5 * 1024 * 1024 * 1024  # 5 GB safety limit
FILENAME_RE = re.compile(r"^backup_\d{8}_\d{4}\.sql\.gz$")


def _ensure_backup_dir() -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)


def _db_params() -> dict[str, str]:
    """Parse DATABASE_URL → {host, port, user, password, dbname}."""
    url = settings.DATABASE_URL
    # Remove SQLAlchemy dialect prefix (e.g. postgresql+psycopg2://)
    if "://" in url:
        raw = re.sub(r"^\w[\w+]*\+\w+://", "postgresql://", url)
    else:
        raw = url
    parsed = urlparse(raw)
    return {
        "host": parsed.hostname or "db",
        "port": str(parsed.port or 5432),
        "user": parsed.username or "postgres",
        "password": parsed.password or "",
        "dbname": (parsed.path or "/").lstrip("/") or "recensement_agricole",
    }


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class BackupInfo:
    filename: str
    size_bytes: int
    created_at: str  # ISO 8601 UTC


@dataclass
class DatabaseStatus:
    db_size: str
    table_count: int
    exploitants_count: int
    exploitations_count: int
    recensements_count: int
    active_connections: int
    db_name: str
    pg_version: str


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_database_status(db: Session) -> DatabaseStatus:
    """Return live database statistics."""
    try:
        result = db.execute(text("""
            SELECT
                pg_size_pretty(pg_database_size(current_database())) AS db_size,
                (SELECT count(*) FROM information_schema.tables
                 WHERE table_schema = 'public' AND table_type = 'BASE TABLE') AS table_count,
                (SELECT count(*) FROM exploitants)      AS exploitants_count,
                (SELECT count(*) FROM exploitations)    AS exploitations_count,
                (SELECT count(*) FROM recensements)     AS recensements_count,
                (SELECT count(*) FROM pg_stat_activity
                 WHERE state = 'active')                AS active_connections,
                current_database()                      AS db_name,
                version()                               AS pg_version
        """)).mappings().fetchone()

        return DatabaseStatus(
            db_size=result["db_size"] or "N/A",
            table_count=int(result["table_count"] or 0),
            exploitants_count=int(result["exploitants_count"] or 0),
            exploitations_count=int(result["exploitations_count"] or 0),
            recensements_count=int(result["recensements_count"] or 0),
            active_connections=int(result["active_connections"] or 0),
            db_name=result["db_name"] or "",
            pg_version=str(result["pg_version"] or ""),
        )
    except Exception as exc:
        logger.exception("get_database_status failed")
        raise RuntimeError(f"Failed to query database status: {exc}") from exc


def create_backup() -> BackupInfo:
    """Run pg_dump | gzip and save to BACKUP_DIR.

    Returns BackupInfo for the created file.
    Raises RuntimeError on failure.
    """
    _ensure_backup_dir()

    params = _db_params()
    now = datetime.now(tz=timezone.utc)
    filename = f"backup_{now.strftime('%Y%m%d_%H%M')}.sql.gz"
    dest_path = BACKUP_DIR / filename

    env = {**os.environ, "PGPASSWORD": params["password"]}

    pg_dump_cmd = [
        "pg_dump",
        "-h", params["host"],
        "-p", params["port"],
        "-U", params["user"],
        "-d", params["dbname"],
        "--no-password",
        "--clean",
        "--if-exists",
        "--no-owner",
        "--no-acl",
        "--format=plain",
    ]

    logger.info("backup: starting pg_dump → %s", dest_path)
    try:
        with open(dest_path, "wb") as out_f:
            pg_dump = subprocess.Popen(
                pg_dump_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env,
            )
            with gzip.open(out_f, "wb") as gz_f:
                assert pg_dump.stdout
                shutil.copyfileobj(pg_dump.stdout, gz_f)

            _, stderr_bytes = pg_dump.communicate()
            returncode = pg_dump.returncode

        if returncode != 0:
            dest_path.unlink(missing_ok=True)
            err_msg = stderr_bytes.decode(errors="replace").strip()
            logger.error("pg_dump failed (code %d): %s", returncode, err_msg)
            raise RuntimeError(f"pg_dump exited with code {returncode}: {err_msg}")

    except Exception:
        dest_path.unlink(missing_ok=True)
        raise

    size = dest_path.stat().st_size
    logger.info("backup: created %s (%d bytes)", filename, size)
    return BackupInfo(
        filename=filename,
        size_bytes=size,
        created_at=now.isoformat(),
    )


def list_backups() -> list[BackupInfo]:
    """Return all backup files sorted newest-first."""
    _ensure_backup_dir()
    infos: list[BackupInfo] = []
    for p in BACKUP_DIR.iterdir():
        if not p.is_file():
            continue
        if not FILENAME_RE.match(p.name):
            continue
        stat = p.stat()
        infos.append(BackupInfo(
            filename=p.name,
            size_bytes=stat.st_size,
            created_at=datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
        ))
    infos.sort(key=lambda x: x.filename, reverse=True)
    return infos


def delete_backup(filename: str) -> None:
    """Delete a backup file by name.  Raises ValueError / FileNotFoundError."""
    _validate_filename(filename)
    path = BACKUP_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Backup not found: {filename}")
    path.unlink()
    logger.info("backup: deleted %s", filename)


def get_backup_path(filename: str) -> Path:
    """Return path to backup file after validation. Raises on invalid/missing."""
    _validate_filename(filename)
    path = BACKUP_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Backup not found: {filename}")
    return path


def restore_backup(file_content: bytes, filename: str) -> None:
    """Restore from an uploaded .sql.gz file.

    Steps:
      1. Write content to a temp file
      2. Decompress with gzip
      3. Run psql to execute the SQL
    """
    _validate_restore_filename(filename)

    params = _db_params()
    env = {**os.environ, "PGPASSWORD": params["password"]}

    tmp_gz = BACKUP_DIR / f"_restore_tmp_{filename}"
    try:
        tmp_gz.write_bytes(file_content)
        logger.info("restore: decompressing %s (%d bytes)", filename, len(file_content))

        psql_cmd = [
            "psql",
            "-h", params["host"],
            "-p", params["port"],
            "-U", params["user"],
            "-d", params["dbname"],
            "--no-password",
            "-v", "ON_ERROR_STOP=1",
        ]

        with gzip.open(tmp_gz, "rb") as gz_f:
            result = subprocess.run(
                psql_cmd,
                stdin=gz_f,
                capture_output=True,
                env=env,
                timeout=600,
            )

        if result.returncode != 0:
            err = result.stderr.decode(errors="replace").strip()
            logger.error("restore: psql failed (code %d): %s", result.returncode, err)
            raise RuntimeError(f"psql exited with code {result.returncode}: {err}")

        logger.info("restore: completed successfully from %s", filename)
    finally:
        tmp_gz.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _validate_filename(filename: str) -> None:
    """Reject path traversal and unexpected filenames."""
    if not filename or "/" in filename or "\\" in filename or ".." in filename:
        raise ValueError(f"Invalid backup filename: {filename!r}")
    if not FILENAME_RE.match(filename):
        raise ValueError(f"Filename does not match expected pattern: {filename!r}")


def _validate_restore_filename(filename: str) -> None:
    """Accept either our own pattern or any safe .sql.gz upload name."""
    if not filename or "/" in filename or "\\" in filename or ".." in filename:
        raise ValueError(f"Invalid filename: {filename!r}")
    if not filename.endswith(".sql.gz"):
        raise ValueError("Only .sql.gz files are accepted for restore")
    safe = re.match(r"^[\w.\-]+$", filename)
    if not safe:
        raise ValueError(f"Unsafe filename: {filename!r}")
