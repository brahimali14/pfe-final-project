import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_activite import TypeActivite
from app.schemas.references.type_activite import TypeActiviteCreate, TypeActiviteUpdate


logger = logging.getLogger(__name__)

class TypeActiviteService:
    @staticmethod
    def get_type_activites(db: Session, skip: int = 0, limit: int = 100) -> List[TypeActivite]:
        logger.debug(f"DB query: get_type_activites")
        return db.query(TypeActivite).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_activite(db: Session, type_activite_id: int) -> Optional[TypeActivite]:
        logger.debug(f"DB query: get_type_activite id={type_activite_id}")
        return db.query(TypeActivite).filter(TypeActivite.id == type_activite_id).first()

    @staticmethod
    def create_type_activite(db: Session, type_activite: TypeActiviteCreate) -> TypeActivite:
        logger.info("Creating type_activite")
        db_type_activite = TypeActivite(**type_activite.model_dump())
        db.add(db_type_activite)
        db.commit()
        db.refresh(db_type_activite)
        return db_type_activite

    @staticmethod
    def update_type_activite(db: Session, type_activite_id: int, type_activite_update: TypeActiviteUpdate) -> Optional[TypeActivite]:
        logger.info(f"Updating type_activite id={type_activite_id}")
        db_type_activite = db.query(TypeActivite).filter(TypeActivite.id == type_activite_id).first()
        if db_type_activite:
            update_data = type_activite_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_activite, field, value)
            db.commit()
            db.refresh(db_type_activite)
        return db_type_activite

    @staticmethod
    def delete_type_activite(db: Session, type_activite_id: int) -> bool:
        logger.info(f"Deleting type_activite id={type_activite_id}")
        db_type_activite = db.query(TypeActivite).filter(TypeActivite.id == type_activite_id).first()
        if db_type_activite:
            db.delete(db_type_activite)
            db.commit()
            return True
        return False
