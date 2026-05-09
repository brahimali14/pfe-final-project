import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.formation_agricole import FormationAgricole
from app.schemas.references.formation_agricole import FormationAgricoleCreate, FormationAgricoleUpdate


logger = logging.getLogger(__name__)

class FormationAgricoleService:
    @staticmethod
    def get_formation_agricoles(db: Session, skip: int = 0, limit: int = 100) -> List[FormationAgricole]:
        logger.debug(f"DB query: get_formation_agricoles")
        return db.query(FormationAgricole).offset(skip).limit(limit).all()

    @staticmethod
    def get_formation_agricole(db: Session, formation_agricole_id: int) -> Optional[FormationAgricole]:
        logger.debug(f"DB query: get_formation_agricole id={formation_agricole_id}")
        return db.query(FormationAgricole).filter(FormationAgricole.id == formation_agricole_id).first()

    @staticmethod
    def create_formation_agricole(db: Session, formation_agricole: FormationAgricoleCreate) -> FormationAgricole:
        logger.info("Creating formation_agricole")
        db_formation_agricole = FormationAgricole(**formation_agricole.model_dump())
        db.add(db_formation_agricole)
        db.commit()
        db.refresh(db_formation_agricole)
        return db_formation_agricole

    @staticmethod
    def update_formation_agricole(db: Session, formation_agricole_id: int, formation_agricole_update: FormationAgricoleUpdate) -> Optional[FormationAgricole]:
        logger.info(f"Updating formation_agricole id={formation_agricole_id}")
        db_formation_agricole = db.query(FormationAgricole).filter(FormationAgricole.id == formation_agricole_id).first()
        if db_formation_agricole:
            update_data = formation_agricole_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_formation_agricole, field, value)
            db.commit()
            db.refresh(db_formation_agricole)
        return db_formation_agricole

    @staticmethod
    def delete_formation_agricole(db: Session, formation_agricole_id: int) -> bool:
        logger.info(f"Deleting formation_agricole id={formation_agricole_id}")
        db_formation_agricole = db.query(FormationAgricole).filter(FormationAgricole.id == formation_agricole_id).first()
        if db_formation_agricole:
            db.delete(db_formation_agricole)
            db.commit()
            return True
        return False
