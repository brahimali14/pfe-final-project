import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_travail import TypeTravail
from app.schemas.references.type_travail import TypeTravailCreate, TypeTravailUpdate


logger = logging.getLogger(__name__)

class TypeTravailService:
    @staticmethod
    def get_type_travails(db: Session, skip: int = 0, limit: int = 100) -> List[TypeTravail]:
        logger.debug(f"DB query: get_type_travails")
        return db.query(TypeTravail).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_travail(db: Session, type_travail_id: int) -> Optional[TypeTravail]:
        logger.debug(f"DB query: get_type_travail id={type_travail_id}")
        return db.query(TypeTravail).filter(TypeTravail.id == type_travail_id).first()

    @staticmethod
    def create_type_travail(db: Session, type_travail: TypeTravailCreate) -> TypeTravail:
        logger.info("Creating type_travail")
        db_type_travail = TypeTravail(**type_travail.model_dump())
        db.add(db_type_travail)
        db.commit()
        db.refresh(db_type_travail)
        return db_type_travail

    @staticmethod
    def update_type_travail(db: Session, type_travail_id: int, type_travail_update: TypeTravailUpdate) -> Optional[TypeTravail]:
        logger.info(f"Updating type_travail id={type_travail_id}")
        db_type_travail = db.query(TypeTravail).filter(TypeTravail.id == type_travail_id).first()
        if db_type_travail:
            update_data = type_travail_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_travail, field, value)
            db.commit()
            db.refresh(db_type_travail)
        return db_type_travail

    @staticmethod
    def delete_type_travail(db: Session, type_travail_id: int) -> bool:
        logger.info(f"Deleting type_travail id={type_travail_id}")
        db_type_travail = db.query(TypeTravail).filter(TypeTravail.id == type_travail_id).first()
        if db_type_travail:
            db.delete(db_type_travail)
            db.commit()
            return True
        return False
