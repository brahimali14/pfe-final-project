import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_batiment import TypeBatiment
from app.schemas.references.type_batiment import TypeBatimentCreate, TypeBatimentUpdate


logger = logging.getLogger(__name__)

class TypeBatimentService:
    @staticmethod
    def get_type_batiments(db: Session, skip: int = 0, limit: int = 100) -> List[TypeBatiment]:
        logger.debug(f"DB query: get_type_batiments")
        return db.query(TypeBatiment).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_batiment(db: Session, type_batiment_id: int) -> Optional[TypeBatiment]:
        logger.debug(f"DB query: get_type_batiment id={type_batiment_id}")
        return db.query(TypeBatiment).filter(TypeBatiment.id == type_batiment_id).first()

    @staticmethod
    def create_type_batiment(db: Session, type_batiment: TypeBatimentCreate) -> TypeBatiment:
        logger.info("Creating type_batiment")
        db_type_batiment = TypeBatiment(**type_batiment.model_dump())
        db.add(db_type_batiment)
        db.commit()
        db.refresh(db_type_batiment)
        return db_type_batiment

    @staticmethod
    def update_type_batiment(db: Session, type_batiment_id: int, type_batiment_update: TypeBatimentUpdate) -> Optional[TypeBatiment]:
        logger.info(f"Updating type_batiment id={type_batiment_id}")
        db_type_batiment = db.query(TypeBatiment).filter(TypeBatiment.id == type_batiment_id).first()
        if db_type_batiment:
            update_data = type_batiment_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_batiment, field, value)
            db.commit()
            db.refresh(db_type_batiment)
        return db_type_batiment

    @staticmethod
    def delete_type_batiment(db: Session, type_batiment_id: int) -> bool:
        logger.info(f"Deleting type_batiment id={type_batiment_id}")
        db_type_batiment = db.query(TypeBatiment).filter(TypeBatiment.id == type_batiment_id).first()
        if db_type_batiment:
            db.delete(db_type_batiment)
            db.commit()
            return True
        return False
