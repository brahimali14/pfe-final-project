import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.references.type_ecoulement import TypeEcoulement
from app.schemas.references.type_ecoulement_schema import TypeEcoulementCreate, TypeEcoulementUpdate

logger = logging.getLogger(__name__)

class TypeEcoulementService:
    @staticmethod
    def get_type_ecoulements(db: Session) -> List[TypeEcoulement]:
        logger.debug(f"DB query: get_type_ecoulements")
        return db.query(TypeEcoulement).all()

    @staticmethod
    def get_type_ecoulement_by_id(db: Session, type_ecoulement_id: int) -> TypeEcoulement:
        logger.debug(f"DB query: get_type_ecoulement_by_id id={type_ecoulement_id}")
        return db.query(TypeEcoulement).filter(TypeEcoulement.id == type_ecoulement_id).first()

    @staticmethod
    def create_type_ecoulement(db: Session, type_ecoulement: TypeEcoulementCreate) -> TypeEcoulement:
        logger.info("Creating type_ecoulement")
        db_type_ecoulement = TypeEcoulement(**type_ecoulement.model_dump())
        db.add(db_type_ecoulement)
        db.commit()
        db.refresh(db_type_ecoulement)
        return db_type_ecoulement

    @staticmethod
    def update_type_ecoulement(db: Session, type_ecoulement_id: int, type_ecoulement_update: TypeEcoulementUpdate) -> TypeEcoulement:
        logger.info(f"Updating type_ecoulement id={type_ecoulement_id}")
        db_type_ecoulement = db.query(TypeEcoulement).filter(TypeEcoulement.id == type_ecoulement_id).first()
        if db_type_ecoulement:
            for key, value in type_ecoulement_update.model_dump(exclude_unset=True).items():
                setattr(db_type_ecoulement, key, value)
            db.commit()
            db.refresh(db_type_ecoulement)
        return db_type_ecoulement

    @staticmethod
    def delete_type_ecoulement(db: Session, type_ecoulement_id: int):
        logger.info(f"Deleting type_ecoulement id={type_ecoulement_id}")
        db_type_ecoulement = db.query(TypeEcoulement).filter(TypeEcoulement.id == type_ecoulement_id).first()
        if db_type_ecoulement:
            db.delete(db_type_ecoulement)
            db.commit()