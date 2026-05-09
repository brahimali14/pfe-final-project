import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.sexe import Sexe
from app.schemas.references.sexe import SexeCreate, SexeUpdate


logger = logging.getLogger(__name__)

class SexeService:
    @staticmethod
    def get_sexes(db: Session, skip: int = 0, limit: int = 100) -> List[Sexe]:
        logger.debug(f"DB query: get_sexes")
        return db.query(Sexe).offset(skip).limit(limit).all()

    @staticmethod
    def get_sexe(db: Session, sexe_id: int) -> Optional[Sexe]:
        logger.debug(f"DB query: get_sexe id={sexe_id}")
        return db.query(Sexe).filter(Sexe.id == sexe_id).first()

    @staticmethod
    def create_sexe(db: Session, sexe: SexeCreate) -> Sexe:
        logger.info("Creating sexe")
        db_sexe = Sexe(**sexe.model_dump())
        db.add(db_sexe)
        db.commit()
        db.refresh(db_sexe)
        return db_sexe

    @staticmethod
    def update_sexe(db: Session, sexe_id: int, sexe_update: SexeUpdate) -> Optional[Sexe]:
        logger.info(f"Updating sexe id={sexe_id}")
        db_sexe = db.query(Sexe).filter(Sexe.id == sexe_id).first()
        if db_sexe:
            update_data = sexe_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_sexe, field, value)
            db.commit()
            db.refresh(db_sexe)
        return db_sexe

    @staticmethod
    def delete_sexe(db: Session, sexe_id: int) -> bool:
        logger.info(f"Deleting sexe id={sexe_id}")
        db_sexe = db.query(Sexe).filter(Sexe.id == sexe_id).first()
        if db_sexe:
            db.delete(db_sexe)
            db.commit()
            return True
        return False
