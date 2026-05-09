import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_superficie import TypeSuperficie
from app.schemas.references.type_superficie import TypeSuperficieCreate, TypeSuperficieUpdate


logger = logging.getLogger(__name__)

class TypeSuperficieService:
    @staticmethod
    def get_type_superficies(db: Session, skip: int = 0, limit: int = 100) -> List[TypeSuperficie]:
        logger.debug(f"DB query: get_type_superficies")
        return db.query(TypeSuperficie).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_superficie(db: Session, type_superficie_id: int) -> Optional[TypeSuperficie]:
        logger.debug(f"DB query: get_type_superficie id={type_superficie_id}")
        return db.query(TypeSuperficie).filter(TypeSuperficie.id == type_superficie_id).first()

    @staticmethod
    def create_type_superficie(db: Session, type_superficie: TypeSuperficieCreate) -> TypeSuperficie:
        logger.info("Creating type_superficie")
        db_type_superficie = TypeSuperficie(**type_superficie.model_dump())
        db.add(db_type_superficie)
        db.commit()
        db.refresh(db_type_superficie)
        return db_type_superficie

    @staticmethod
    def update_type_superficie(db: Session, type_superficie_id: int, type_superficie_update: TypeSuperficieUpdate) -> Optional[TypeSuperficie]:
        logger.info(f"Updating type_superficie id={type_superficie_id}")
        db_type_superficie = db.query(TypeSuperficie).filter(TypeSuperficie.id == type_superficie_id).first()
        if db_type_superficie:
            update_data = type_superficie_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_superficie, field, value)
            db.commit()
            db.refresh(db_type_superficie)
        return db_type_superficie

    @staticmethod
    def delete_type_superficie(db: Session, type_superficie_id: int) -> bool:
        logger.info(f"Deleting type_superficie id={type_superficie_id}")
        db_type_superficie = db.query(TypeSuperficie).filter(TypeSuperficie.id == type_superficie_id).first()
        if db_type_superficie:
            db.delete(db_type_superficie)
            db.commit()
            return True
        return False
