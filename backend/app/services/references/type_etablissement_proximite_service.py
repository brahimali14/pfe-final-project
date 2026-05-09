import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.references.type_etablissement_proximite import TypeEtablissementProximite
from app.schemas.references.type_etablissement_proximite_schema import TypeEtablissementProximiteCreate, TypeEtablissementProximiteUpdate

logger = logging.getLogger(__name__)

class TypeEtablissementProximiteService:
    @staticmethod
    def get_type_etablissements_proximite(db: Session) -> List[TypeEtablissementProximite]:
        logger.debug(f"DB query: get_type_etablissements_proximite")
        return db.query(TypeEtablissementProximite).all()

    @staticmethod
    def get_type_etablissement_proximite_by_id(db: Session, type_etablissement_proximite_id: int) -> TypeEtablissementProximite:
        logger.debug(f"DB query: get_type_etablissement_proximite_by_id id={type_etablissement_proximite_id}")
        return db.query(TypeEtablissementProximite).filter(TypeEtablissementProximite.id == type_etablissement_proximite_id).first()

    @staticmethod
    def create_type_etablissement_proximite(db: Session, type_etablissement_proximite: TypeEtablissementProximiteCreate) -> TypeEtablissementProximite:
        logger.info("Creating type_etablissement_proximite")
        db_type_etablissement_proximite = TypeEtablissementProximite(**type_etablissement_proximite.model_dump())
        db.add(db_type_etablissement_proximite)
        db.commit()
        db.refresh(db_type_etablissement_proximite)
        return db_type_etablissement_proximite

    @staticmethod
    def update_type_etablissement_proximite(db: Session, type_etablissement_proximite_id: int, type_etablissement_proximite_update: TypeEtablissementProximiteUpdate) -> TypeEtablissementProximite:
        logger.info(f"Updating type_etablissement_proximite id={type_etablissement_proximite_id}")
        db_type_etablissement_proximite = db.query(TypeEtablissementProximite).filter(TypeEtablissementProximite.id == type_etablissement_proximite_id).first()
        if db_type_etablissement_proximite:
            for key, value in type_etablissement_proximite_update.model_dump(exclude_unset=True).items():
                setattr(db_type_etablissement_proximite, key, value)
            db.commit()
            db.refresh(db_type_etablissement_proximite)
        return db_type_etablissement_proximite

    @staticmethod
    def delete_type_etablissement_proximite(db: Session, type_etablissement_proximite_id: int):
        logger.info(f"Deleting type_etablissement_proximite id={type_etablissement_proximite_id}")
        db_type_etablissement_proximite = db.query(TypeEtablissementProximite).filter(TypeEtablissementProximite.id == type_etablissement_proximite_id).first()
        if db_type_etablissement_proximite:
            db.delete(db_type_etablissement_proximite)
            db.commit()