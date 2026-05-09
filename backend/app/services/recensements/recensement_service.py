import logging
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.recensements.recensement import Recensement
from app.schemas.recensements.recensement_schema import RecensementCreate, RecensementUpdate
from app.services.audit_service import AuditService
from app.services.anomaly_service import AnomalyService
from app.utils.pagination import normalize_pagination
from fastapi import HTTPException

if TYPE_CHECKING:
    from app.core.territory import TerritoryScope

logger = logging.getLogger(__name__)

class RecensementService:
    # ------------------------------------------------------------------
    # Recensements — ownership-scoped
    # ------------------------------------------------------------------
    @staticmethod
    def get_recensements(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        campagne_id: Optional[int] = None,
        status_id: Optional[int] = None,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
        territory_scope: "TerritoryScope | None" = None,
    ) -> List[Recensement]:
        skip, limit = normalize_pagination(skip, limit)
        logger.debug(f"DB query: get_recensements skip={skip} limit={limit} campagne_id={campagne_id}")
        query = db.query(Recensement)
        if campagne_id is not None:
            query = query.filter(Recensement.campagne_id == campagne_id)
        if status_id is not None:
            query = query.filter(Recensement.status_id == status_id)
        if owner_user_id is not None and not is_privileged:
            query = query.filter(Recensement.recenseur_id == owner_user_id)
        if territory_scope is not None and not territory_scope.is_national:
            from app.utils.territory_filter import apply_territory_filter  # noqa: PLC0415

            query = apply_territory_filter(db, query, territory_scope, "recensement")
        return query.order_by(Recensement.id).offset(skip).limit(limit).all()

    @staticmethod
    def get_recensement_by_id(
        db: Session,
        recensement_id: int,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> Optional[Recensement]:
        logger.debug(f"DB query: get_recensement_by_id id={recensement_id}")
        obj = db.query(Recensement).filter(Recensement.id == recensement_id).first()
        if obj is None:
            return None
        if owner_user_id is not None and not is_privileged:
            if obj.recenseur_id != owner_user_id:
                return None
        return obj

    @staticmethod
    def create_recensement(
        db: Session,
        recensement: RecensementCreate,
        owner_user_id: int,
    ) -> Recensement:
        logger.info("Creating recensement")
        # A-4: Pre-check for duplicate (campagne_id, exploitation_id) to give a clear 409 error
        existing = db.query(Recensement).filter(
            Recensement.campagne_id == recensement.campagne_id,
            Recensement.exploitation_id == recensement.exploitation_id,
        ).first()
        if existing is not None:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Un dossier de recensement existe déjà pour cette exploitation dans cette campagne. "
                    "/ يوجد مسبقاً ملف إحصاء لهذه المستغلة في هذه الحملة."
                ),
            )
        data = recensement.model_dump()
        data["recenseur_id"] = owner_user_id
        # P0-5: Always start at status 1 ("En cours").
        # Status can only advance via DossierWorkflowService.change_status().
        data["status_id"] = 1
        db_recensement = Recensement(**data)
        db.add(db_recensement)
        try:
            db.flush()
            AuditService.log_mutation(
                db=db,
                entity_type="recensement",
                entity_id=db_recensement.id,
                action="create",
                user_id=owner_user_id,
                before_data=None,
                after_data=AuditService.model_to_dict(db_recensement),
            )
            AnomalyService.detect_anomalies(db=db, exploitation_id=db_recensement.exploitation_id)
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Invalid campagne_id or exploitation_id")
        db.refresh(db_recensement)
        return db_recensement

    @staticmethod
    def update_recensement(
        db: Session,
        recensement_id: int,
        recensement_update: RecensementUpdate,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> Optional[Recensement]:
        logger.info(f"Updating recensement id={recensement_id}")
        db_recensement = db.query(Recensement).filter(Recensement.id == recensement_id).first()
        if db_recensement is None:
            return None
        if owner_user_id is not None and not is_privileged:
            if db_recensement.recenseur_id != owner_user_id:
                raise HTTPException(status_code=403, detail="Not allowed to update this recensement")
        before_data = AuditService.model_to_dict(db_recensement)
        update_data = recensement_update.model_dump(exclude_unset=True)
        update_data.pop("status_id", None)
        for key, value in update_data.items():
            setattr(db_recensement, key, value)
        try:
            AuditService.log_mutation(
                db=db,
                entity_type="recensement",
                entity_id=db_recensement.id,
                action="update",
                user_id=owner_user_id,
                before_data=before_data,
                after_data=AuditService.model_to_dict(db_recensement),
            )
            AnomalyService.detect_anomalies(db=db, exploitation_id=db_recensement.exploitation_id)
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Update violates a constraint")
        db.refresh(db_recensement)
        return db_recensement

    @staticmethod
    def delete_recensement(
        db: Session,
        recensement_id: int,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> bool:
        logger.info(f"Deleting recensement id={recensement_id}")
        db_recensement = db.query(Recensement).filter(Recensement.id == recensement_id).first()
        if db_recensement is None:
            return False
        if owner_user_id is not None and not is_privileged:
            if db_recensement.recenseur_id != owner_user_id:
                raise HTTPException(status_code=403, detail="Not allowed to delete this recensement")
        before_data = AuditService.model_to_dict(db_recensement)
        exploitation_id = db_recensement.exploitation_id
        db.delete(db_recensement)
        AuditService.log_mutation(
            db=db,
            entity_type="recensement",
            entity_id=recensement_id,
            action="delete",
            user_id=owner_user_id,
            before_data=before_data,
            after_data=None,
        )
        db.flush()
        AnomalyService.detect_anomalies(db=db, exploitation_id=exploitation_id)
        db.commit()
        return True

    # ------------------------------------------------------------------
    # Ownership guard — used by sub-resource routers
    # ------------------------------------------------------------------
    @staticmethod
    def assert_recensement_owner(
        db: Session,
        recensement_id: int,
        owner_user_id: int,
        is_privileged: bool,
    ) -> Recensement:
        """Return the Recensement or raise 404/403."""
        obj = db.query(Recensement).filter(Recensement.id == recensement_id).first()
        if obj is None:
            raise HTTPException(status_code=404, detail="Recensement not found")
        if not is_privileged and obj.recenseur_id != owner_user_id:
            raise HTTPException(status_code=403, detail="Not allowed to access this recensement")
        return obj