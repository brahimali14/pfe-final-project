import logging
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from datetime import datetime

from app.models.recensements.dossier_workflow import DossierWorkflowTransition
from app.models.recensements.recensement import Recensement
from app.schemas.dossier_workflow import DossierWorkflowTransitionCreate
from app.services.audit_service import AuditService

logger = logging.getLogger(__name__)

# Status workflow definition: allowed transitions
WORKFLOW_RULES = {
    1: [2],          # "En cours" -> can go to "Recensé"
    2: [3, 1],       # "Recensé" -> can go to "Contrôlé" or back to "En cours"
    3: [4, 5],       # "Contrôlé" -> can go to "Validé" or "Rejeté"
    4: [],           # "Validé" -> terminal state
    5: [1],          # "Rejeté" -> can go back to "En cours"
}

STATUS_NAMES = {
    1: "En cours",
    2: "Recensé",
    3: "Contrôlé",
    4: "Validé",
    5: "Rejeté"
}

# ---------------------------------------------------------------------------
# Per-transition role enforcement
# Maps (from_status_id, to_status_id) → frozenset of allowed role names.
# Roles not in the frozenset for a given transition are rejected with 403.
# ---------------------------------------------------------------------------
TRANSITION_ROLE_RULES: dict[tuple[int, int], frozenset] = {
    (1, 2): frozenset({"agent", "supervisor", "admin"}),          # Agent submits dossier
    (2, 1): frozenset({"controleur", "supervisor", "admin"}),     # Controleur sends back to agent
    (2, 3): frozenset({"controleur", "supervisor", "admin"}),     # Controleur confirms control
    (3, 4): frozenset({"supervisor", "admin"}),                   # Supervisor validates
    (3, 5): frozenset({"supervisor", "admin"}),                   # Supervisor rejects
    (5, 1): frozenset({"agent", "supervisor", "admin"}),          # Reopen rejected dossier
}


class DossierWorkflowService:
    """Service for managing census folder status workflow"""

    @staticmethod
    def get_workflow_history(
        db: Session,
        recensement_id: int,
    ) -> dict:
        """Get complete workflow history for a census folder"""
        
        # Get current status
        recensement = db.query(Recensement).filter(
            Recensement.id == recensement_id
        ).first()
        
        if not recensement:
            raise HTTPException(status_code=404, detail="Dossier de recensement non trouvé")
        
        # Get all transitions
        transitions = db.query(DossierWorkflowTransition).filter(
            DossierWorkflowTransition.recensement_id == recensement_id
        ).order_by(DossierWorkflowTransition.created_at.asc()).all()
        
        return {
            "current_status_id": recensement.status_id,
            "current_status_fr": STATUS_NAMES.get(recensement.status_id or 1),
            "transitions": transitions
        }

    @staticmethod
    def can_transition(from_status_id: int, to_status_id: int) -> bool:
        """Check if transition is allowed"""
        if not from_status_id:
            from_status_id = 1  # Default to "En cours"
        
        allowed = WORKFLOW_RULES.get(from_status_id, [])
        return to_status_id in allowed

    @staticmethod
    def change_status(
        db: Session,
        recensement_id: int,
        new_status_id: int,
        user_id: int,
        notes: Optional[str] = None,
    ) -> DossierWorkflowTransition:
        """Change status of a census folder and record transition"""
        
        # Get current census
        recensement = db.query(Recensement).filter(
            Recensement.id == recensement_id
        ).first()
        
        if not recensement:
            raise HTTPException(status_code=404, detail="Dossier de recensement non trouvé")
        
        current_status_id = recensement.status_id or 1

        if new_status_id == 5 and not (notes and str(notes).strip()):
            raise HTTPException(
                status_code=400,
                detail="Les notes sont obligatoires pour rejeter un dossier",
            )
        
        # Verify transition is allowed
        if not DossierWorkflowService.can_transition(current_status_id, new_status_id):
            allowed_statuses = WORKFLOW_RULES.get(current_status_id, [])
            raise HTTPException(
                status_code=400,
                detail=f"Transition non autorisée: de '{STATUS_NAMES.get(current_status_id)}' vers '{STATUS_NAMES.get(new_status_id)}'"
            )
        
        try:
            before_data = {
                "status_id": current_status_id,
                "status_name": STATUS_NAMES.get(current_status_id),
            }

            # Record transition
            transition = DossierWorkflowTransition(
                recensement_id=recensement_id,
                from_status_id=current_status_id,
                to_status_id=new_status_id,
                user_id=user_id,
                notes=notes,
            )
            db.add(transition)
            
            # Update status
            recensement.status_id = new_status_id
            recensement.updated_at = datetime.utcnow() if hasattr(recensement, 'updated_at') else None

            AuditService.log_mutation(
                db=db,
                entity_type="recensement_workflow",
                entity_id=recensement_id,
                action="transition",
                user_id=user_id,
                before_data=before_data,
                after_data={
                    "status_id": new_status_id,
                    "status_name": STATUS_NAMES.get(new_status_id),
                    "notes": notes,
                    "from_status_id": current_status_id,
                    "to_status_id": new_status_id,
                },
            )
            
            db.commit()
            db.refresh(transition)
            
            logger.info(
                f"Status changed for dossier {recensement_id}: "
                f"{STATUS_NAMES.get(current_status_id)} -> {STATUS_NAMES.get(new_status_id)} "
                f"by user {user_id}"
            )
            
            return transition
        except IntegrityError as exc:
            db.rollback()
            logger.error(f"Error changing status: {str(exc)}", exc_info=True)
            raise HTTPException(status_code=400, detail="Erreur lors du changement de statut") from exc
        except Exception as exc:
            db.rollback()
            logger.error(f"Unexpected error changing status: {str(exc)}", exc_info=True)
            raise

    @staticmethod
    def get_allowed_transitions(status_id: Optional[int]) -> List[dict]:
        """Get list of allowed transitions from current status"""
        if not status_id:
            status_id = 1
        
        allowed_ids = WORKFLOW_RULES.get(status_id, [])
        return [
            {
                "status_id": sid,
                "status_name": STATUS_NAMES.get(sid),
                "requires_notes": sid == 5  # Rejections require notes
            }
            for sid in allowed_ids
        ]
