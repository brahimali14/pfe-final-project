import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.models.recensements.recensement import Recensement
from app.schemas.dossier_workflow import DossierWorkflowTransition
from app.services.auth_service import AuthService
from app.services.dossier_workflow_service import (
    DossierWorkflowService,
    TRANSITION_ROLE_RULES,
)

router = APIRouter(prefix="/dossiers", tags=["workflow"])
logger = logging.getLogger(__name__)

# Elevated roles that don't need ownership checks
_ELEVATED_ROLES = frozenset({"supervisor", "admin"})
# Controleur role constant
_CONTROLEUR = "controleur"
_AGENT = "agent"


def _get_user_roles(db: Session, user_id: int) -> frozenset:
    return frozenset(role.lower() for role in AuthService.get_user_roles(db, user_id))


@router.get("/{dossier_id}/workflow/history", response_model=dict)
def get_workflow_history(
    dossier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get workflow history for a census folder"""
    logger.info(f"GET workflow history for dossier {dossier_id}")
    try:
        history = DossierWorkflowService.get_workflow_history(db, dossier_id)
        return history
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting workflow history: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur lors de la récupération de l'historique")


@router.get("/{dossier_id}/workflow/transitions", response_model=List[dict])
def get_allowed_transitions(
    dossier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get allowed status transitions for the current user and dossier."""
    logger.info(f"GET allowed transitions for dossier {dossier_id}")
    try:
        dossier = db.query(Recensement).filter(Recensement.id == dossier_id).first()
        if not dossier:
            raise HTTPException(status_code=404, detail="Dossier non trouvé")

        current_status_id = dossier.status_id or 1
        user_roles = _get_user_roles(db, current_user.id)
        all_transitions = DossierWorkflowService.get_allowed_transitions(current_status_id)

        filtered = []
        for t in all_transitions:
            key = (current_status_id, t["status_id"])
            allowed_roles = TRANSITION_ROLE_RULES.get(key, frozenset())
            if not user_roles.intersection(allowed_roles):
                continue
            # Agents without elevated access can only operate on their own dossiers
            is_elevated = bool(user_roles.intersection(_ELEVATED_ROLES))
            if not is_elevated and _AGENT in user_roles and dossier.recenseur_id != current_user.id:
                continue
            filtered.append(t)

        return filtered
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting allowed transitions: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur lors de la récupération des transitions autorisées")


@router.post("/{dossier_id}/workflow/change-status", response_model=DossierWorkflowTransition)
def change_status(
    dossier_id: int,
    new_status_id: int,
    notes: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Change status of a census folder — role and ownership enforced per transition."""
    logger.info(f"POST change status for dossier {dossier_id} to status {new_status_id}")

    dossier = db.query(Recensement).filter(Recensement.id == dossier_id).first()
    if not dossier:
        raise HTTPException(status_code=404, detail="Dossier non trouvé")

    current_status_id = dossier.status_id or 1
    user_roles = _get_user_roles(db, current_user.id)

    # 1. Check role is allowed for this specific transition
    key = (current_status_id, new_status_id)
    allowed_roles = TRANSITION_ROLE_RULES.get(key, frozenset())
    if not user_roles.intersection(allowed_roles):
        from app.services.dossier_workflow_service import STATUS_NAMES
        raise HTTPException(
            status_code=403,
            detail=(
                f"Votre rôle ({', '.join(sorted(user_roles))}) ne permet pas la transition "
                f"'{STATUS_NAMES.get(current_status_id)}' → '{STATUS_NAMES.get(new_status_id)}'"
            ),
        )

    # 2. For agents (without elevated access), enforce dossier ownership
    is_elevated = bool(user_roles.intersection(_ELEVATED_ROLES))
    if not is_elevated and _AGENT in user_roles:
        if dossier.recenseur_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Vous ne pouvez modifier que vos propres dossiers",
            )

    try:
        transition = DossierWorkflowService.change_status(
            db=db,
            recensement_id=dossier_id,
            new_status_id=new_status_id,
            user_id=current_user.id,
            notes=notes,
        )
        return transition
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error changing status: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur lors du changement de statut")
