import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.rbac import PRIVILEGED_ROLES
from app.dependencies.auth import require_roles
from app.models.auth.users import User
from app.models.recensements.dossier_workflow import DossierWorkflowTransition
from app.schemas.audit_log import AuditLogRead
from app.services.audit_service import AuditService
from app.services.dossier_workflow_service import STATUS_NAMES

router = APIRouter(
    prefix="/audit",
    tags=["audit"],
    dependencies=[Depends(require_roles(*PRIVILEGED_ROLES))],
)
logger = logging.getLogger(__name__)


def _with_user_metadata(db: Session, logs: list) -> list[AuditLogRead]:
    user_ids = sorted({log.user_id for log in logs if log.user_id is not None})
    users_map: dict[int, User] = {}
    if user_ids:
        users = db.query(User).filter(User.id.in_(user_ids)).all()
        users_map = {u.id: u for u in users}

    enriched: list[AuditLogRead] = []
    for log in logs:
        user = users_map.get(log.user_id) if log.user_id is not None else None
        display_name = None
        email = None
        if user:
            display_name = f"{(user.prenom_fr or user.prenom_ar or '').strip()} {(user.nom_fr or user.nom_ar or '').strip()}".strip() or None
            email = user.email

        enriched.append(
            AuditLogRead(
                id=log.id,
                entity_type=log.entity_type,
                entity_id=log.entity_id,
                action=log.action,
                user_id=log.user_id,
                timestamp=log.timestamp,
                before_data=log.before_data,
                after_data=log.after_data,
                user_display_name=display_name,
                user_email=email,
            )
        )
    return enriched


def _transitions_to_audit_entries(db: Session, transitions: list) -> list[AuditLogRead]:
    """M-8: Convert DossierWorkflowTransition rows to AuditLogRead shape.

    - entity_type = "dossier_workflow"
    - action      = "transition"
    - entity_id   = recensement_id
    - before_data = {"status_id": from, "status": name}
    - after_data  = {"status_id": to, "status": name, "notes": ...}
    """
    user_ids = sorted({t.user_id for t in transitions if t.user_id is not None})
    users_map: dict[int, User] = {}
    if user_ids:
        users = db.query(User).filter(User.id.in_(user_ids)).all()
        users_map = {u.id: u for u in users}

    result: list[AuditLogRead] = []
    for t in transitions:
        user = users_map.get(t.user_id) if t.user_id is not None else None
        display_name = None
        email = None
        if user:
            display_name = f"{(user.prenom_fr or user.prenom_ar or '').strip()} {(user.nom_fr or user.nom_ar or '').strip()}".strip() or None
            email = user.email

        # Normalize naive datetime to UTC-aware for consistent sorting
        ts = t.created_at
        if ts is not None and ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)

        result.append(AuditLogRead(
            id=t.id,
            entity_type="dossier_workflow",
            entity_id=t.recensement_id,
            action="transition",
            user_id=t.user_id,
            timestamp=ts,
            before_data=(
                {"status_id": t.from_status_id, "status": STATUS_NAMES.get(t.from_status_id, "?")}
                if t.from_status_id is not None else None
            ),
            after_data={
                "status_id": t.to_status_id,
                "status": STATUS_NAMES.get(t.to_status_id, "?"),
                "notes": t.notes,
            },
            user_display_name=display_name,
            user_email=email,
        ))
    return result


def _query_transitions(
    db: Session,
    user_id: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    limit: int = 500,
) -> list:
    q = db.query(DossierWorkflowTransition)
    if user_id is not None:
        q = q.filter(DossierWorkflowTransition.user_id == user_id)
    if date_from:
        q = q.filter(DossierWorkflowTransition.created_at >= date_from)
    if date_to:
        q = q.filter(DossierWorkflowTransition.created_at <= date_to)
    return q.order_by(DossierWorkflowTransition.created_at.desc()).limit(limit).all()


@router.get("", response_model=list[AuditLogRead])
def get_audit_logs(
    skip: int = 0,
    limit: int = 200,
    entity_type: str | None = None,
    user_id: int | None = None,
    action: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    db: Session = Depends(get_db),
):
    """M-8: Unified audit view — merges AuditLog + DossierWorkflowTransition.

    Routing logic:
    - action=transition OR entity_type=dossier_workflow → transitions only
    - action=create/update/delete OR entity_type=<other> → audit log only
    - No filters → both sources merged, sorted by timestamp desc
    """
    logger.info("GET audit logs (unified)")
    fetch_limit = skip + limit  # over-fetch to allow merge-sort-slice

    include_audit = (
        (action is None or action != "transition") and
        (entity_type is None or entity_type != "dossier_workflow")
    )
    include_workflow = (
        (action is None or action == "transition") and
        (entity_type is None or entity_type == "dossier_workflow")
    )

    all_entries: list[AuditLogRead] = []

    if include_audit:
        logs = AuditService.get_logs(
            db=db,
            skip=0,
            limit=fetch_limit,
            entity_type=entity_type,
            user_id=user_id,
            action=action,
            date_from=date_from,
            date_to=date_to,
        )
        all_entries.extend(_with_user_metadata(db, logs))

    if include_workflow:
        transitions = _query_transitions(
            db, user_id=user_id, date_from=date_from, date_to=date_to, limit=fetch_limit
        )
        all_entries.extend(_transitions_to_audit_entries(db, transitions))

    all_entries.sort(key=lambda x: x.timestamp, reverse=True)
    return all_entries[skip: skip + limit]


@router.get("/{entity_type}/{entity_id}", response_model=list[AuditLogRead])
def get_entity_audit_logs(
    entity_type: str,
    entity_id: int,
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
):
    logger.info("GET entity audit logs entity_type=%s entity_id=%s", entity_type, entity_id)

    # For dossier_workflow entity type, query the workflow transitions table
    if entity_type == "dossier_workflow":
        transitions = (
            db.query(DossierWorkflowTransition)
            .filter(DossierWorkflowTransition.recensement_id == entity_id)
            .order_by(DossierWorkflowTransition.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return _transitions_to_audit_entries(db, transitions)

    logs = AuditService.get_logs_for_entity(
        db=db,
        entity_type=entity_type,
        entity_id=entity_id,
        skip=skip,
        limit=limit,
    )
    return _with_user_metadata(db, logs)

