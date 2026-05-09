import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_ouvrage_eau import TypeOuvrageEau
from app.schemas.references.type_ouvrage_eau import TypeOuvrageEauCreate, TypeOuvrageEauUpdate


logger = logging.getLogger(__name__)

class TypeOuvrageEauService:
    @staticmethod
    def get_type_ouvrage_eaus(db: Session, skip: int = 0, limit: int = 100) -> List[TypeOuvrageEau]:
        logger.debug(f"DB query: get_type_ouvrage_eaus")
        return db.query(TypeOuvrageEau).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_ouvrage_eau(db: Session, type_ouvrage_eau_id: int) -> Optional[TypeOuvrageEau]:
        logger.debug(f"DB query: get_type_ouvrage_eau id={type_ouvrage_eau_id}")
        return db.query(TypeOuvrageEau).filter(TypeOuvrageEau.id == type_ouvrage_eau_id).first()

    @staticmethod
    def create_type_ouvrage_eau(db: Session, type_ouvrage_eau: TypeOuvrageEauCreate) -> TypeOuvrageEau:
        logger.info("Creating type_ouvrage_eau")
        db_type_ouvrage_eau = TypeOuvrageEau(**type_ouvrage_eau.model_dump())
        db.add(db_type_ouvrage_eau)
        db.commit()
        db.refresh(db_type_ouvrage_eau)
        return db_type_ouvrage_eau

    @staticmethod
    def update_type_ouvrage_eau(db: Session, type_ouvrage_eau_id: int, type_ouvrage_eau_update: TypeOuvrageEauUpdate) -> Optional[TypeOuvrageEau]:
        logger.info(f"Updating type_ouvrage_eau id={type_ouvrage_eau_id}")
        db_type_ouvrage_eau = db.query(TypeOuvrageEau).filter(TypeOuvrageEau.id == type_ouvrage_eau_id).first()
        if db_type_ouvrage_eau:
            update_data = type_ouvrage_eau_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_ouvrage_eau, field, value)
            db.commit()
            db.refresh(db_type_ouvrage_eau)
        return db_type_ouvrage_eau

    @staticmethod
    def delete_type_ouvrage_eau(db: Session, type_ouvrage_eau_id: int) -> bool:
        logger.info(f"Deleting type_ouvrage_eau id={type_ouvrage_eau_id}")
        db_type_ouvrage_eau = db.query(TypeOuvrageEau).filter(TypeOuvrageEau.id == type_ouvrage_eau_id).first()
        if db_type_ouvrage_eau:
            db.delete(db_type_ouvrage_eau)
            db.commit()
            return True
        return False
