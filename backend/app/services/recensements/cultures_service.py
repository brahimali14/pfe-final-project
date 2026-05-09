import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.recensements.cultures import Culture, Arbre
from app.schemas.recensements.cultures_schema import CultureCreate, CultureUpdate, ArbreCreate, ArbreUpdate

logger = logging.getLogger(__name__)

class CulturesService:
    @staticmethod
    def get_cultures(db: Session, recensement_id: int | None = None) -> List[Culture]:
        logger.debug(f"DB query: get_cultures recensement_id={recensement_id}")
        query = db.query(Culture)
        if recensement_id is not None:
            query = query.filter(Culture.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_culture_by_id(db: Session, recensement_id: int, type_culture_id: int) -> Culture:
        logger.debug(f"DB query: get_culture_by_id id={recensement_id}")
        return db.query(Culture).filter(Culture.recensement_id == recensement_id, Culture.type_culture_id == type_culture_id).first()

    @staticmethod
    def create_culture(db: Session, culture: CultureCreate) -> Culture:
        logger.info("Creating culture")
        db_culture = Culture(**culture.model_dump())
        db.add(db_culture)
        db.commit()
        db.refresh(db_culture)
        return db_culture

    @staticmethod
    def update_culture(db: Session, recensement_id: int, type_culture_id: int, culture_update: CultureUpdate) -> Culture:
        logger.info(f"Updating culture id={recensement_id}")
        db_culture = db.query(Culture).filter(Culture.recensement_id == recensement_id, Culture.type_culture_id == type_culture_id).first()
        if db_culture:
            for key, value in culture_update.model_dump(exclude_unset=True).items():
                setattr(db_culture, key, value)
            db.commit()
            db.refresh(db_culture)
        return db_culture

    @staticmethod
    def delete_culture(db: Session, recensement_id: int, type_culture_id: int):
        logger.info(f"Deleting culture id={recensement_id}")
        db_culture = db.query(Culture).filter(Culture.recensement_id == recensement_id, Culture.type_culture_id == type_culture_id).first()
        if db_culture:
            db.delete(db_culture)
            db.commit()

    @staticmethod
    def get_arbres(db: Session, recensement_id: int | None = None) -> List[Arbre]:
        logger.debug(f"DB query: get_arbres recensement_id={recensement_id}")
        query = db.query(Arbre)
        if recensement_id is not None:
            query = query.filter(Arbre.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_arbre_by_id(db: Session, recensement_id: int, type_arbre_id: int) -> Arbre:
        logger.debug(f"DB query: get_arbre_by_id id={recensement_id}")
        return db.query(Arbre).filter(Arbre.recensement_id == recensement_id, Arbre.type_arbre_id == type_arbre_id).first()

    @staticmethod
    def create_arbre(db: Session, arbre: ArbreCreate) -> Arbre:
        logger.info("Creating arbre")
        db_arbre = Arbre(**arbre.model_dump())
        db.add(db_arbre)
        db.commit()
        db.refresh(db_arbre)
        return db_arbre

    @staticmethod
    def update_arbre(db: Session, recensement_id: int, type_arbre_id: int, arbre_update: ArbreUpdate) -> Arbre:
        logger.info(f"Updating arbre id={recensement_id}")
        db_arbre = db.query(Arbre).filter(Arbre.recensement_id == recensement_id, Arbre.type_arbre_id == type_arbre_id).first()
        if db_arbre:
            for key, value in arbre_update.model_dump(exclude_unset=True).items():
                setattr(db_arbre, key, value)
            db.commit()
            db.refresh(db_arbre)
        return db_arbre

    @staticmethod
    def delete_arbre(db: Session, recensement_id: int, type_arbre_id: int):
        logger.info(f"Deleting arbre id={recensement_id}")
        db_arbre = db.query(Arbre).filter(Arbre.recensement_id == recensement_id, Arbre.type_arbre_id == type_arbre_id).first()
        if db_arbre:
            db.delete(db_arbre)
            db.commit()