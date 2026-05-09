import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_ruche import TypeRuche
from app.schemas.references.type_ruche import TypeRucheCreate, TypeRucheUpdate


logger = logging.getLogger(__name__)

class TypeRucheService:
    @staticmethod
    def get_type_ruches(db: Session, skip: int = 0, limit: int = 100) -> List[TypeRuche]:
        logger.debug(f"DB query: get_type_ruches")
        return db.query(TypeRuche).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_ruche(db: Session, type_ruche_id: int) -> Optional[TypeRuche]:
        logger.debug(f"DB query: get_type_ruche id={type_ruche_id}")
        return db.query(TypeRuche).filter(TypeRuche.id == type_ruche_id).first()

    @staticmethod
    def create_type_ruche(db: Session, type_ruche: TypeRucheCreate) -> TypeRuche:
        logger.info("Creating type_ruche")
        db_type_ruche = TypeRuche(**type_ruche.model_dump())
        db.add(db_type_ruche)
        db.commit()
        db.refresh(db_type_ruche)
        return db_type_ruche

    @staticmethod
    def update_type_ruche(db: Session, type_ruche_id: int, type_ruche_update: TypeRucheUpdate) -> Optional[TypeRuche]:
        logger.info(f"Updating type_ruche id={type_ruche_id}")
        db_type_ruche = db.query(TypeRuche).filter(TypeRuche.id == type_ruche_id).first()
        if db_type_ruche:
            update_data = type_ruche_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_ruche, field, value)
            db.commit()
            db.refresh(db_type_ruche)
        return db_type_ruche

    @staticmethod
    def delete_type_ruche(db: Session, type_ruche_id: int) -> bool:
        logger.info(f"Deleting type_ruche id={type_ruche_id}")
        db_type_ruche = db.query(TypeRuche).filter(TypeRuche.id == type_ruche_id).first()
        if db_type_ruche:
            db.delete(db_type_ruche)
            db.commit()
            return True
        return False
