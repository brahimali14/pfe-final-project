import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_aviculture import TypeAviculture
from app.schemas.references.type_aviculture import TypeAvicultureCreate, TypeAvicultureUpdate


logger = logging.getLogger(__name__)

class TypeAvicultureService:
    @staticmethod
    def get_type_avicultures(db: Session, skip: int = 0, limit: int = 100) -> List[TypeAviculture]:
        logger.debug(f"DB query: get_type_avicultures")
        return db.query(TypeAviculture).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_aviculture(db: Session, type_aviculture_id: int) -> Optional[TypeAviculture]:
        logger.debug(f"DB query: get_type_aviculture id={type_aviculture_id}")
        return db.query(TypeAviculture).filter(TypeAviculture.id == type_aviculture_id).first()

    @staticmethod
    def create_type_aviculture(db: Session, type_aviculture: TypeAvicultureCreate) -> TypeAviculture:
        logger.info("Creating type_aviculture")
        db_type_aviculture = TypeAviculture(**type_aviculture.model_dump())
        db.add(db_type_aviculture)
        db.commit()
        db.refresh(db_type_aviculture)
        return db_type_aviculture

    @staticmethod
    def update_type_aviculture(db: Session, type_aviculture_id: int, type_aviculture_update: TypeAvicultureUpdate) -> Optional[TypeAviculture]:
        logger.info(f"Updating type_aviculture id={type_aviculture_id}")
        db_type_aviculture = db.query(TypeAviculture).filter(TypeAviculture.id == type_aviculture_id).first()
        if db_type_aviculture:
            update_data = type_aviculture_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_aviculture, field, value)
            db.commit()
            db.refresh(db_type_aviculture)
        return db_type_aviculture

    @staticmethod
    def delete_type_aviculture(db: Session, type_aviculture_id: int) -> bool:
        logger.info(f"Deleting type_aviculture id={type_aviculture_id}")
        db_type_aviculture = db.query(TypeAviculture).filter(TypeAviculture.id == type_aviculture_id).first()
        if db_type_aviculture:
            db.delete(db_type_aviculture)
            db.commit()
            return True
        return False
