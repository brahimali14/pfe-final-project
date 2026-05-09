import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.mode_irrigation import ModeIrrigation
from app.schemas.references.mode_irrigation import ModeIrrigationCreate, ModeIrrigationUpdate


logger = logging.getLogger(__name__)

class ModeIrrigationService:
    @staticmethod
    def get_mode_irrigations(db: Session, skip: int = 0, limit: int = 100) -> List[ModeIrrigation]:
        logger.debug(f"DB query: get_mode_irrigations")
        return db.query(ModeIrrigation).offset(skip).limit(limit).all()

    @staticmethod
    def get_mode_irrigation(db: Session, mode_irrigation_id: int) -> Optional[ModeIrrigation]:
        logger.debug(f"DB query: get_mode_irrigation id={mode_irrigation_id}")
        return db.query(ModeIrrigation).filter(ModeIrrigation.id == mode_irrigation_id).first()

    @staticmethod
    def create_mode_irrigation(db: Session, mode_irrigation: ModeIrrigationCreate) -> ModeIrrigation:
        logger.info("Creating mode_irrigation")
        db_mode_irrigation = ModeIrrigation(**mode_irrigation.model_dump())
        db.add(db_mode_irrigation)
        db.commit()
        db.refresh(db_mode_irrigation)
        return db_mode_irrigation

    @staticmethod
    def update_mode_irrigation(db: Session, mode_irrigation_id: int, mode_irrigation_update: ModeIrrigationUpdate) -> Optional[ModeIrrigation]:
        logger.info(f"Updating mode_irrigation id={mode_irrigation_id}")
        db_mode_irrigation = db.query(ModeIrrigation).filter(ModeIrrigation.id == mode_irrigation_id).first()
        if db_mode_irrigation:
            update_data = mode_irrigation_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_mode_irrigation, field, value)
            db.commit()
            db.refresh(db_mode_irrigation)
        return db_mode_irrigation

    @staticmethod
    def delete_mode_irrigation(db: Session, mode_irrigation_id: int) -> bool:
        logger.info(f"Deleting mode_irrigation id={mode_irrigation_id}")
        db_mode_irrigation = db.query(ModeIrrigation).filter(ModeIrrigation.id == mode_irrigation_id).first()
        if db_mode_irrigation:
            db.delete(db_mode_irrigation)
            db.commit()
            return True
        return False
