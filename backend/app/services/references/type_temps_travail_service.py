import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_temps_travail import TypeTempsTravail
from app.schemas.references.type_temps_travail import TypeTempsTravailCreate, TypeTempsTravailUpdate


logger = logging.getLogger(__name__)

class TypeTempsTravailService:
    @staticmethod
    def get_type_temps_travails(db: Session, skip: int = 0, limit: int = 100) -> List[TypeTempsTravail]:
        logger.debug(f"DB query: get_type_temps_travails")
        return db.query(TypeTempsTravail).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_temps_travail(db: Session, type_temps_travail_id: int) -> Optional[TypeTempsTravail]:
        logger.debug(f"DB query: get_type_temps_travail id={type_temps_travail_id}")
        return db.query(TypeTempsTravail).filter(TypeTempsTravail.id == type_temps_travail_id).first()

    @staticmethod
    def create_type_temps_travail(db: Session, type_temps_travail: TypeTempsTravailCreate) -> TypeTempsTravail:
        logger.info("Creating type_temps_travail")
        db_type_temps_travail = TypeTempsTravail(**type_temps_travail.model_dump())
        db.add(db_type_temps_travail)
        db.commit()
        db.refresh(db_type_temps_travail)
        return db_type_temps_travail

    @staticmethod
    def update_type_temps_travail(db: Session, type_temps_travail_id: int, type_temps_travail_update: TypeTempsTravailUpdate) -> Optional[TypeTempsTravail]:
        logger.info(f"Updating type_temps_travail id={type_temps_travail_id}")
        db_type_temps_travail = db.query(TypeTempsTravail).filter(TypeTempsTravail.id == type_temps_travail_id).first()
        if db_type_temps_travail:
            update_data = type_temps_travail_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_temps_travail, field, value)
            db.commit()
            db.refresh(db_type_temps_travail)
        return db_type_temps_travail

    @staticmethod
    def delete_type_temps_travail(db: Session, type_temps_travail_id: int) -> bool:
        logger.info(f"Deleting type_temps_travail id={type_temps_travail_id}")
        db_type_temps_travail = db.query(TypeTempsTravail).filter(TypeTempsTravail.id == type_temps_travail_id).first()
        if db_type_temps_travail:
            db.delete(db_type_temps_travail)
            db.commit()
            return True
        return False
