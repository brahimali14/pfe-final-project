import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_accessibilite import TypeAccessibilite
from app.schemas.references.type_accessibilite import TypeAccessibiliteCreate, TypeAccessibiliteUpdate


logger = logging.getLogger(__name__)

class TypeAccessibiliteService:
    @staticmethod
    def get_type_accessibilites(db: Session, skip: int = 0, limit: int = 100) -> List[TypeAccessibilite]:
        logger.debug(f"DB query: get_type_accessibilites")
        return db.query(TypeAccessibilite).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_accessibilite(db: Session, type_accessibilite_id: int) -> Optional[TypeAccessibilite]:
        logger.debug(f"DB query: get_type_accessibilite id={type_accessibilite_id}")
        return db.query(TypeAccessibilite).filter(TypeAccessibilite.id == type_accessibilite_id).first()

    @staticmethod
    def create_type_accessibilite(db: Session, type_accessibilite: TypeAccessibiliteCreate) -> TypeAccessibilite:
        logger.info("Creating type_accessibilite")
        db_type_accessibilite = TypeAccessibilite(**type_accessibilite.model_dump())
        db.add(db_type_accessibilite)
        db.commit()
        db.refresh(db_type_accessibilite)
        return db_type_accessibilite

    @staticmethod
    def update_type_accessibilite(db: Session, type_accessibilite_id: int, type_accessibilite_update: TypeAccessibiliteUpdate) -> Optional[TypeAccessibilite]:
        logger.info(f"Updating type_accessibilite id={type_accessibilite_id}")
        db_type_accessibilite = db.query(TypeAccessibilite).filter(TypeAccessibilite.id == type_accessibilite_id).first()
        if db_type_accessibilite:
            update_data = type_accessibilite_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_accessibilite, field, value)
            db.commit()
            db.refresh(db_type_accessibilite)
        return db_type_accessibilite

    @staticmethod
    def delete_type_accessibilite(db: Session, type_accessibilite_id: int) -> bool:
        logger.info(f"Deleting type_accessibilite id={type_accessibilite_id}")
        db_type_accessibilite = db.query(TypeAccessibilite).filter(TypeAccessibilite.id == type_accessibilite_id).first()
        if db_type_accessibilite:
            db.delete(db_type_accessibilite)
            db.commit()
            return True
        return False
