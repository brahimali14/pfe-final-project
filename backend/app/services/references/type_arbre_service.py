import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_arbre import TypeArbre
from app.schemas.references.type_arbre import TypeArbreCreate, TypeArbreUpdate


logger = logging.getLogger(__name__)

class TypeArbreService:
    @staticmethod
    def get_type_arbres(db: Session, skip: int = 0, limit: int = 100) -> List[TypeArbre]:
        logger.debug(f"DB query: get_type_arbres")
        return db.query(TypeArbre).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_arbre(db: Session, type_arbre_id: int) -> Optional[TypeArbre]:
        logger.debug(f"DB query: get_type_arbre id={type_arbre_id}")
        return db.query(TypeArbre).filter(TypeArbre.id == type_arbre_id).first()

    @staticmethod
    def create_type_arbre(db: Session, type_arbre: TypeArbreCreate) -> TypeArbre:
        logger.info("Creating type_arbre")
        db_type_arbre = TypeArbre(**type_arbre.model_dump())
        db.add(db_type_arbre)
        db.commit()
        db.refresh(db_type_arbre)
        return db_type_arbre

    @staticmethod
    def update_type_arbre(db: Session, type_arbre_id: int, type_arbre_update: TypeArbreUpdate) -> Optional[TypeArbre]:
        logger.info(f"Updating type_arbre id={type_arbre_id}")
        db_type_arbre = db.query(TypeArbre).filter(TypeArbre.id == type_arbre_id).first()
        if db_type_arbre:
            update_data = type_arbre_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_arbre, field, value)
            db.commit()
            db.refresh(db_type_arbre)
        return db_type_arbre

    @staticmethod
    def delete_type_arbre(db: Session, type_arbre_id: int) -> bool:
        logger.info(f"Deleting type_arbre id={type_arbre_id}")
        db_type_arbre = db.query(TypeArbre).filter(TypeArbre.id == type_arbre_id).first()
        if db_type_arbre:
            db.delete(db_type_arbre)
            db.commit()
            return True
        return False
