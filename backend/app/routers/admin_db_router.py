"""Admin — Database Management & Backup router.

Endpoints:
  GET  /admin/db/status               — live DB metrics
  POST /admin/db/backup               — create a new backup (pg_dump)
  GET  /admin/db/backups              — list all backup files
  GET  /admin/db/backups/{filename}   — download a backup file
  DELETE /admin/db/backups/{filename} — delete a backup file
  POST /admin/db/restore              — restore from uploaded .sql.gz

Security: ALL endpoints require the ADMIN role.
Audit: every mutating action is logged via AuditService.
"""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.rbac import RoleEnum
from app.dependencies.auth import get_current_user, require_roles
from app.models.auth.users import User
from app.services import backup_service
from app.services.audit_service import AuditService

router = APIRouter(
    prefix="/admin/db",
    tags=["admin-db"],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_ADMIN_ONLY = Depends(require_roles(RoleEnum.ADMIN))


def _current_user(
    current_user: User = Depends(get_current_user),
) -> User:
    return current_user


# ---------------------------------------------------------------------------
# Status
# ---------------------------------------------------------------------------

@router.get("/status", summary="DB status metrics")
def get_db_status(
    db: Session = Depends(get_db),
    _user: User = Depends(_current_user),
):
    """Return live database statistics (size, table count, record counts, connections)."""
    logger.info("GET /admin/db/status user_id=%s", _user.id)
    try:
        s = backup_service.get_database_status(db)
        return {
            "db_name": s.db_name,
            "db_size": s.db_size,
            "table_count": s.table_count,
            "exploitants_count": s.exploitants_count,
            "exploitations_count": s.exploitations_count,
            "recensements_count": s.recensements_count,
            "active_connections": s.active_connections,
            "pg_version": s.pg_version,
        }
    except Exception as exc:
        logger.exception("db_status failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


# ---------------------------------------------------------------------------
# Backup — Create
# ---------------------------------------------------------------------------

@router.post("/backup", status_code=status.HTTP_201_CREATED, summary="Create backup")
def create_backup(
    db: Session = Depends(get_db),
    current_user: User = Depends(_current_user),
):
    """Run pg_dump and save a compressed backup to /backups."""
    logger.info("POST /admin/db/backup user_id=%s", current_user.id)
    try:
        info = backup_service.create_backup()
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    AuditService.log_mutation(
        db=db,
        entity_type="database",
        entity_id=0,
        action="backup_created",
        user_id=current_user.id,
        before_data=None,
        after_data={"filename": info.filename, "size_bytes": info.size_bytes},
    )
    db.commit()

    return {
        "filename": info.filename,
        "size_bytes": info.size_bytes,
        "created_at": info.created_at,
    }


# ---------------------------------------------------------------------------
# Backup — List
# ---------------------------------------------------------------------------

@router.get("/backups", summary="List backups")
def list_backups(
    _user: User = Depends(_current_user),
):
    """Return list of backup files with filename, size, and creation date."""
    logger.info("GET /admin/db/backups user_id=%s", _user.id)
    infos = backup_service.list_backups()
    return [
        {"filename": i.filename, "size_bytes": i.size_bytes, "created_at": i.created_at}
        for i in infos
    ]


# ---------------------------------------------------------------------------
# Backup — Download
# ---------------------------------------------------------------------------

@router.get("/backups/{filename}", summary="Download backup")
def download_backup(
    filename: str,
    _user: User = Depends(_current_user),
):
    """Stream a backup file to the client."""
    logger.info("GET /admin/db/backups/%s user_id=%s", filename, _user.id)
    try:
        path: Path = backup_service.get_backup_path(filename)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return FileResponse(
        path=str(path),
        media_type="application/gzip",
        filename=filename,
    )


# ---------------------------------------------------------------------------
# Backup — Delete
# ---------------------------------------------------------------------------

@router.delete("/backups/{filename}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete backup")
def delete_backup(
    filename: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(_current_user),
):
    """Delete a backup file permanently."""
    logger.info("DELETE /admin/db/backups/%s user_id=%s", filename, current_user.id)
    try:
        backup_service.delete_backup(filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    AuditService.log_mutation(
        db=db,
        entity_type="database",
        entity_id=0,
        action="backup_deleted",
        user_id=current_user.id,
        before_data={"filename": filename},
        after_data=None,
    )
    db.commit()


# ---------------------------------------------------------------------------
# Restore
# ---------------------------------------------------------------------------

@router.post("/restore", summary="Restore database from backup")
async def restore_database(
    confirmed: bool = Form(..., description="Must be true to proceed"),
    file: UploadFile = File(..., description=".sql.gz backup file"),
    db: Session = Depends(get_db),
    current_user: User = Depends(_current_user),
):
    """Restore the database from an uploaded .sql.gz file.

    Requires `confirmed=true` in the form body as an explicit safety gate.
    WARNING: This overwrites the current database.
    """
    logger.warning(
        "POST /admin/db/restore user_id=%s filename=%s confirmed=%s",
        current_user.id, file.filename, confirmed,
    )

    if not confirmed:
        raise HTTPException(
            status_code=400,
            detail="Restore not confirmed. Set confirmed=true to proceed.",
        )

    filename = file.filename or "upload.sql.gz"
    content = await file.read()

    if len(content) > backup_service.MAX_BACKUP_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Backup file exceeds 5 GB limit")

    AuditService.log_mutation(
        db=db,
        entity_type="database",
        entity_id=0,
        action="backup_restore_started",
        user_id=current_user.id,
        before_data=None,
        after_data={"filename": filename, "size_bytes": len(content)},
    )
    db.commit()

    try:
        backup_service.restore_backup(content, filename)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    # Re-open a new DB connection since the restore may have wiped the old session
    try:
        AuditService.log_mutation(
            db=db,
            entity_type="database",
            entity_id=0,
            action="backup_restored",
            user_id=current_user.id,
            before_data=None,
            after_data={"filename": filename},
        )
        db.commit()
    except Exception:
        logger.warning("Could not write post-restore audit log (DB was just replaced)")

    return {"status": "restored", "filename": filename}
