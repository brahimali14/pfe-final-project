import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.references.type_marche import TypeMarche
from app.schemas.references.type_marche_schema import TypeMarcheCreate, TypeMarcheUpdate

logger = logging.getLogger(__name__)

class TypeMarcheService:
    @staticmethod
    def get_type_marches(db: Session) -> List[TypeMarche]:
        logger.debug(f"DB query: get_type_marches")
        return db.query(TypeMarche).all()

    @staticmethod
    def get_type_marche_by_id(db: Session, type_marche_id: int) -> TypeMarche:
        logger.debug(f"DB query: get_type_marche_by_id id={type_marche_id}")
        return db.query(TypeMarche).filter(TypeMarche.id == type_marche_id).first()

    @staticmethod
    def create_type_marche(db: Session, type_marche: TypeMarcheCreate) -> TypeMarche:
        logger.info("Creating type_marche")
        db_type_marche = TypeMarche(**type_marche.model_dump())
        db.add(db_type_marche)
        db.commit()
        db.refresh(db_type_marche)
        return db_type_marche

    @staticmethod
    def update_type_marche(db: Session, type_marche_id: int, type_marche_update: TypeMarcheUpdate) -> TypeMarche:
        logger.info(f"Updating type_marche id={type_marche_id}")
        db_type_marche = db.query(TypeMarche).filter(TypeMarche.id == type_marche_id).first()
        if db_type_marche:
            for key, value in type_marche_update.model_dump(exclude_unset=True).items():
                setattr(db_type_marche, key, value)
            db.commit()
            db.refresh(db_type_marche)
        return db_type_marche

    @staticmethod
    def delete_type_marche(db: Session, type_marche_id: int):
        logger.info(f"Deleting type_marche id={type_marche_id}")
        db_type_marche = db.query(TypeMarche).filter(TypeMarche.id == type_marche_id).first()
        if db_type_marche:
            db.delete(db_type_marche)
            db.commit()