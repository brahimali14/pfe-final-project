import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.mode_stockage_eau import ModeStockageEau
from app.schemas.references.mode_stockage_eau import ModeStockageEauCreate, ModeStockageEauUpdate


logger = logging.getLogger(__name__)

class ModeStockageEauService:
    @staticmethod
    def get_mode_stockage_eaus(db: Session, skip: int = 0, limit: int = 100) -> List[ModeStockageEau]:
        logger.debug(f"DB query: get_mode_stockage_eaus")
        return db.query(ModeStockageEau).offset(skip).limit(limit).all()

    @staticmethod
    def get_mode_stockage_eau(db: Session, mode_stockage_eau_id: int) -> Optional[ModeStockageEau]:
        logger.debug(f"DB query: get_mode_stockage_eau id={mode_stockage_eau_id}")
        return db.query(ModeStockageEau).filter(ModeStockageEau.id == mode_stockage_eau_id).first()

    @staticmethod
    def create_mode_stockage_eau(db: Session, mode_stockage_eau: ModeStockageEauCreate) -> ModeStockageEau:
        logger.info("Creating mode_stockage_eau")
        db_mode_stockage_eau = ModeStockageEau(**mode_stockage_eau.model_dump())
        db.add(db_mode_stockage_eau)
        db.commit()
        db.refresh(db_mode_stockage_eau)
        return db_mode_stockage_eau

    @staticmethod
    def update_mode_stockage_eau(db: Session, mode_stockage_eau_id: int, mode_stockage_eau_update: ModeStockageEauUpdate) -> Optional[ModeStockageEau]:
        logger.info(f"Updating mode_stockage_eau id={mode_stockage_eau_id}")
        db_mode_stockage_eau = db.query(ModeStockageEau).filter(ModeStockageEau.id == mode_stockage_eau_id).first()
        if db_mode_stockage_eau:
            update_data = mode_stockage_eau_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_mode_stockage_eau, field, value)
            db.commit()
            db.refresh(db_mode_stockage_eau)
        return db_mode_stockage_eau

    @staticmethod
    def delete_mode_stockage_eau(db: Session, mode_stockage_eau_id: int) -> bool:
        logger.info(f"Deleting mode_stockage_eau id={mode_stockage_eau_id}")
        db_mode_stockage_eau = db.query(ModeStockageEau).filter(ModeStockageEau.id == mode_stockage_eau_id).first()
        if db_mode_stockage_eau:
            db.delete(db_mode_stockage_eau)
            db.commit()
            return True
        return False
