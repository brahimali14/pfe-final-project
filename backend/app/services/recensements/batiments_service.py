import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.recensements.batiments import Batiment, Materiel, MainOeuvre, MenageAgricole
from app.schemas.recensements.batiments_schema import BatimentCreate, BatimentUpdate, MaterielCreate, MaterielUpdate, MainOeuvreCreate, MainOeuvreUpdate, MenageAgricoleCreate, MenageAgricoleUpdate

logger = logging.getLogger(__name__)

class BatimentsService:
    @staticmethod
    def get_batiments(db: Session, recensement_id: int | None = None) -> List[Batiment]:
        logger.debug(f"DB query: get_batiments recensement_id={recensement_id}")
        query = db.query(Batiment)
        if recensement_id is not None:
            query = query.filter(Batiment.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_batiment_by_id(db: Session, recensement_id: int, type_batiment_id: int) -> Batiment:
        logger.debug(f"DB query: get_batiment_by_id id={recensement_id}")
        return db.query(Batiment).filter(Batiment.recensement_id == recensement_id, Batiment.type_batiment_id == type_batiment_id).first()

    @staticmethod
    def create_batiment(db: Session, batiment: BatimentCreate) -> Batiment:
        logger.info("Creating batiment")
        db_batiment = Batiment(**batiment.model_dump())
        db.add(db_batiment)
        db.commit()
        db.refresh(db_batiment)
        return db_batiment

    @staticmethod
    def update_batiment(db: Session, recensement_id: int, type_batiment_id: int, batiment_update: BatimentUpdate) -> Batiment:
        logger.info(f"Updating batiment id={recensement_id}")
        db_batiment = db.query(Batiment).filter(Batiment.recensement_id == recensement_id, Batiment.type_batiment_id == type_batiment_id).first()
        if db_batiment:
            for key, value in batiment_update.model_dump(exclude_unset=True).items():
                setattr(db_batiment, key, value)
            db.commit()
            db.refresh(db_batiment)
        return db_batiment

    @staticmethod
    def delete_batiment(db: Session, recensement_id: int, type_batiment_id: int):
        logger.info(f"Deleting batiment id={recensement_id}")
        db_batiment = db.query(Batiment).filter(Batiment.recensement_id == recensement_id, Batiment.type_batiment_id == type_batiment_id).first()
        if db_batiment:
            db.delete(db_batiment)
            db.commit()

    @staticmethod
    def get_materiels(db: Session, recensement_id: int | None = None) -> List[Materiel]:
        logger.debug(f"DB query: get_materiels recensement_id={recensement_id}")
        query = db.query(Materiel)
        if recensement_id is not None:
            query = query.filter(Materiel.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_materiel_by_id(db: Session, recensement_id: int, type_materiel_id: int) -> Materiel:
        logger.debug(f"DB query: get_materiel_by_id id={recensement_id}")
        return db.query(Materiel).filter(Materiel.recensement_id == recensement_id, Materiel.type_materiel_id == type_materiel_id).first()

    @staticmethod
    def create_materiel(db: Session, materiel: MaterielCreate) -> Materiel:
        logger.info("Creating materiel")
        db_materiel = Materiel(**materiel.model_dump())
        db.add(db_materiel)
        db.commit()
        db.refresh(db_materiel)
        return db_materiel

    @staticmethod
    def update_materiel(db: Session, recensement_id: int, type_materiel_id: int, materiel_update: MaterielUpdate) -> Materiel:
        logger.info(f"Updating materiel id={recensement_id}")
        db_materiel = db.query(Materiel).filter(Materiel.recensement_id == recensement_id, Materiel.type_materiel_id == type_materiel_id).first()
        if db_materiel:
            for key, value in materiel_update.model_dump(exclude_unset=True).items():
                setattr(db_materiel, key, value)
            db.commit()
            db.refresh(db_materiel)
        return db_materiel

    @staticmethod
    def delete_materiel(db: Session, recensement_id: int, type_materiel_id: int):
        logger.info(f"Deleting materiel id={recensement_id}")
        db_materiel = db.query(Materiel).filter(Materiel.recensement_id == recensement_id, Materiel.type_materiel_id == type_materiel_id).first()
        if db_materiel:
            db.delete(db_materiel)
            db.commit()

    @staticmethod
    def get_main_oeuvre(db: Session, recensement_id: int | None = None) -> List[MainOeuvre]:
        logger.debug(f"DB query: get_main_oeuvre recensement_id={recensement_id}")
        query = db.query(MainOeuvre)
        if recensement_id is not None:
            query = query.filter(MainOeuvre.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_main_oeuvre_by_id(db: Session, recensement_id: int, type_travail_id: int, sexe_id: int, type_temps_id: int) -> MainOeuvre:
        logger.debug(f"DB query: get_main_oeuvre_by_id id={recensement_id}")
        return db.query(MainOeuvre).filter(MainOeuvre.recensement_id == recensement_id, MainOeuvre.type_travail_id == type_travail_id, MainOeuvre.sexe_id == sexe_id, MainOeuvre.type_temps_id == type_temps_id).first()

    @staticmethod
    def create_main_oeuvre(db: Session, main_oeuvre: MainOeuvreCreate) -> MainOeuvre:
        logger.info("Creating main_oeuvre")
        db_main_oeuvre = MainOeuvre(**main_oeuvre.model_dump())
        db.add(db_main_oeuvre)
        db.commit()
        db.refresh(db_main_oeuvre)
        return db_main_oeuvre

    @staticmethod
    def update_main_oeuvre(db: Session, recensement_id: int, type_travail_id: int, sexe_id: int, type_temps_id: int, main_oeuvre_update: MainOeuvreUpdate) -> MainOeuvre:
        logger.info(f"Updating main_oeuvre id={recensement_id}")
        db_main_oeuvre = db.query(MainOeuvre).filter(MainOeuvre.recensement_id == recensement_id, MainOeuvre.type_travail_id == type_travail_id, MainOeuvre.sexe_id == sexe_id, MainOeuvre.type_temps_id == type_temps_id).first()
        if db_main_oeuvre:
            for key, value in main_oeuvre_update.model_dump(exclude_unset=True).items():
                setattr(db_main_oeuvre, key, value)
            db.commit()
            db.refresh(db_main_oeuvre)
        return db_main_oeuvre

    @staticmethod
    def delete_main_oeuvre(db: Session, recensement_id: int, type_travail_id: int, sexe_id: int, type_temps_id: int):
        logger.info(f"Deleting main_oeuvre id={recensement_id}")
        db_main_oeuvre = db.query(MainOeuvre).filter(MainOeuvre.recensement_id == recensement_id, MainOeuvre.type_travail_id == type_travail_id, MainOeuvre.sexe_id == sexe_id, MainOeuvre.type_temps_id == type_temps_id).first()
        if db_main_oeuvre:
            db.delete(db_main_oeuvre)
            db.commit()

    @staticmethod
    def get_menage_agricole(db: Session, recensement_id: int | None = None) -> List[MenageAgricole]:
        logger.debug(f"DB query: get_menage_agricole recensement_id={recensement_id}")
        query = db.query(MenageAgricole)
        if recensement_id is not None:
            query = query.filter(MenageAgricole.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_menage_agricole_by_id(db: Session, recensement_id: int) -> MenageAgricole:
        logger.debug(f"DB query: get_menage_agricole_by_id id={recensement_id}")
        return db.query(MenageAgricole).filter(MenageAgricole.recensement_id == recensement_id).first()

    @staticmethod
    def create_menage_agricole(db: Session, menage_agricole: MenageAgricoleCreate) -> MenageAgricole:
        logger.info("Creating menage_agricole")
        db_menage_agricole = MenageAgricole(**menage_agricole.model_dump())
        db.add(db_menage_agricole)
        db.commit()
        db.refresh(db_menage_agricole)
        return db_menage_agricole

    @staticmethod
    def update_menage_agricole(db: Session, recensement_id: int, menage_agricole_update: MenageAgricoleUpdate) -> MenageAgricole:
        logger.info(f"Updating menage_agricole id={recensement_id}")
        db_menage_agricole = db.query(MenageAgricole).filter(MenageAgricole.recensement_id == recensement_id).first()
        if db_menage_agricole:
            for key, value in menage_agricole_update.model_dump(exclude_unset=True).items():
                setattr(db_menage_agricole, key, value)
            db.commit()
            db.refresh(db_menage_agricole)
        return db_menage_agricole

    @staticmethod
    def delete_menage_agricole(db: Session, recensement_id: int):
        logger.info(f"Deleting menage_agricole id={recensement_id}")
        db_menage_agricole = db.query(MenageAgricole).filter(MenageAgricole.recensement_id == recensement_id).first()
        if db_menage_agricole:
            db.delete(db_menage_agricole)
            db.commit()