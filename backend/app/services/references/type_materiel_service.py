import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_materiel import TypeMateriel
from app.schemas.references.type_materiel import TypeMaterielCreate, TypeMaterielUpdate


logger = logging.getLogger(__name__)

class TypeMaterielService:
    @staticmethod
    def get_type_materiels(db: Session, skip: int = 0, limit: int = 100) -> List[TypeMateriel]:
        logger.debug(f"DB query: get_type_materiels")
        return db.query(TypeMateriel).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_materiel(db: Session, type_materiel_id: int) -> Optional[TypeMateriel]:
        logger.debug(f"DB query: get_type_materiel id={type_materiel_id}")
        return db.query(TypeMateriel).filter(TypeMateriel.id == type_materiel_id).first()

    @staticmethod
    def create_type_materiel(db: Session, type_materiel: TypeMaterielCreate) -> TypeMateriel:
        logger.info("Creating type_materiel")
        db_type_materiel = TypeMateriel(**type_materiel.model_dump())
        db.add(db_type_materiel)
        db.commit()
        db.refresh(db_type_materiel)
        return db_type_materiel

    @staticmethod
    def update_type_materiel(db: Session, type_materiel_id: int, type_materiel_update: TypeMaterielUpdate) -> Optional[TypeMateriel]:
        logger.info(f"Updating type_materiel id={type_materiel_id}")
        db_type_materiel = db.query(TypeMateriel).filter(TypeMateriel.id == type_materiel_id).first()
        if db_type_materiel:
            update_data = type_materiel_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_materiel, field, value)
            db.commit()
            db.refresh(db_type_materiel)
        return db_type_materiel

    @staticmethod
    def delete_type_materiel(db: Session, type_materiel_id: int) -> bool:
        logger.info(f"Deleting type_materiel id={type_materiel_id}")
        db_type_materiel = db.query(TypeMateriel).filter(TypeMateriel.id == type_materiel_id).first()
        if db_type_materiel:
            db.delete(db_type_materiel)
            db.commit()
            return True
        return False
