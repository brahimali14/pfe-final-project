import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_culture import TypeCulture
from app.schemas.references.type_culture import TypeCultureCreate, TypeCultureUpdate


logger = logging.getLogger(__name__)

class TypeCultureService:
    @staticmethod
    def get_type_cultures(db: Session, skip: int = 0, limit: int = 100) -> List[TypeCulture]:
        logger.debug(f"DB query: get_type_cultures")
        return db.query(TypeCulture).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_culture(db: Session, type_culture_id: int) -> Optional[TypeCulture]:
        logger.debug(f"DB query: get_type_culture id={type_culture_id}")
        return db.query(TypeCulture).filter(TypeCulture.id == type_culture_id).first()

    @staticmethod
    def create_type_culture(db: Session, type_culture: TypeCultureCreate) -> TypeCulture:
        logger.info("Creating type_culture")
        db_type_culture = TypeCulture(**type_culture.model_dump())
        db.add(db_type_culture)
        db.commit()
        db.refresh(db_type_culture)
        return db_type_culture

    @staticmethod
    def update_type_culture(db: Session, type_culture_id: int, type_culture_update: TypeCultureUpdate) -> Optional[TypeCulture]:
        logger.info(f"Updating type_culture id={type_culture_id}")
        db_type_culture = db.query(TypeCulture).filter(TypeCulture.id == type_culture_id).first()
        if db_type_culture:
            update_data = type_culture_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_culture, field, value)
            db.commit()
            db.refresh(db_type_culture)
        return db_type_culture

    @staticmethod
    def delete_type_culture(db: Session, type_culture_id: int) -> bool:
        logger.info(f"Deleting type_culture id={type_culture_id}")
        db_type_culture = db.query(TypeCulture).filter(TypeCulture.id == type_culture_id).first()
        if db_type_culture:
            db.delete(db_type_culture)
            db.commit()
            return True
        return False
