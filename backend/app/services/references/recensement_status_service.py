import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.recensement_status import RecensementStatus
from app.schemas.references.recensement_status import RecensementStatusCreate, RecensementStatusUpdate


logger = logging.getLogger(__name__)

class RecensementStatusService:
    @staticmethod
    def get_recensement_statuss(db: Session, skip: int = 0, limit: int = 100) -> List[RecensementStatus]:
        logger.debug(f"DB query: get_recensement_statuss")
        return db.query(RecensementStatus).offset(skip).limit(limit).all()

    @staticmethod
    def get_recensement_status(db: Session, recensement_status_id: int) -> Optional[RecensementStatus]:
        logger.debug(f"DB query: get_recensement_status id={recensement_status_id}")
        return db.query(RecensementStatus).filter(RecensementStatus.id == recensement_status_id).first()

    @staticmethod
    def create_recensement_status(db: Session, recensement_status: RecensementStatusCreate) -> RecensementStatus:
        logger.info("Creating recensement_status")
        db_recensement_status = RecensementStatus(**recensement_status.model_dump())
        db.add(db_recensement_status)
        db.commit()
        db.refresh(db_recensement_status)
        return db_recensement_status

    @staticmethod
    def update_recensement_status(db: Session, recensement_status_id: int, recensement_status_update: RecensementStatusUpdate) -> Optional[RecensementStatus]:
        logger.info(f"Updating recensement_status id={recensement_status_id}")
        db_recensement_status = db.query(RecensementStatus).filter(RecensementStatus.id == recensement_status_id).first()
        if db_recensement_status:
            update_data = recensement_status_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_recensement_status, field, value)
            db.commit()
            db.refresh(db_recensement_status)
        return db_recensement_status

    @staticmethod
    def delete_recensement_status(db: Session, recensement_status_id: int) -> bool:
        logger.info(f"Deleting recensement_status id={recensement_status_id}")
        db_recensement_status = db.query(RecensementStatus).filter(RecensementStatus.id == recensement_status_id).first()
        if db_recensement_status:
            db.delete(db_recensement_status)
            db.commit()
            return True
        return False
