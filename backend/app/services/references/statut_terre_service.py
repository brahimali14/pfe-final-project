import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.statut_terre import StatutTerre
from app.schemas.references.statut_terre import StatutTerreCreate, StatutTerreUpdate


logger = logging.getLogger(__name__)

class StatutTerreService:
    @staticmethod
    def get_statut_terres(db: Session, skip: int = 0, limit: int = 100) -> List[StatutTerre]:
        logger.debug(f"DB query: get_statut_terres")
        return db.query(StatutTerre).offset(skip).limit(limit).all()

    @staticmethod
    def get_statut_terre(db: Session, statut_terre_id: int) -> Optional[StatutTerre]:
        logger.debug(f"DB query: get_statut_terre id={statut_terre_id}")
        return db.query(StatutTerre).filter(StatutTerre.id == statut_terre_id).first()

    @staticmethod
    def create_statut_terre(db: Session, statut_terre: StatutTerreCreate) -> StatutTerre:
        logger.info("Creating statut_terre")
        db_statut_terre = StatutTerre(**statut_terre.model_dump())
        db.add(db_statut_terre)
        db.commit()
        db.refresh(db_statut_terre)
        return db_statut_terre

    @staticmethod
    def update_statut_terre(db: Session, statut_terre_id: int, statut_terre_update: StatutTerreUpdate) -> Optional[StatutTerre]:
        logger.info(f"Updating statut_terre id={statut_terre_id}")
        db_statut_terre = db.query(StatutTerre).filter(StatutTerre.id == statut_terre_id).first()
        if db_statut_terre:
            update_data = statut_terre_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_statut_terre, field, value)
            db.commit()
            db.refresh(db_statut_terre)
        return db_statut_terre

    @staticmethod
    def delete_statut_terre(db: Session, statut_terre_id: int) -> bool:
        logger.info(f"Deleting statut_terre id={statut_terre_id}")
        db_statut_terre = db.query(StatutTerre).filter(StatutTerre.id == statut_terre_id).first()
        if db_statut_terre:
            db.delete(db_statut_terre)
            db.commit()
            return True
        return False
