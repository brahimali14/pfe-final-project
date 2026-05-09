import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.recensements.eau import OuvrageEau, Irrigation, Intrant
from app.schemas.recensements.eau_schema import OuvrageEauCreate, OuvrageEauUpdate, IrrigationCreate, IrrigationUpdate, IntrantCreate, IntrantUpdate

logger = logging.getLogger(__name__)

class EauService:
    @staticmethod
    def get_ouvrages_eau(db: Session, recensement_id: int | None = None) -> List[OuvrageEau]:
        logger.debug(f"DB query: get_ouvrages_eau recensement_id={recensement_id}")
        query = db.query(OuvrageEau)
        if recensement_id is not None:
            query = query.filter(OuvrageEau.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_ouvrage_eau_by_id(db: Session, recensement_id: int, type_ouvrage_id: int) -> OuvrageEau:
        logger.debug(f"DB query: get_ouvrage_eau_by_id id={recensement_id}")
        return db.query(OuvrageEau).filter(OuvrageEau.recensement_id == recensement_id, OuvrageEau.type_ouvrage_id == type_ouvrage_id).first()

    @staticmethod
    def create_ouvrage_eau(db: Session, ouvrage_eau: OuvrageEauCreate) -> OuvrageEau:
        logger.info("Creating ouvrage_eau")
        db_ouvrage_eau = OuvrageEau(**ouvrage_eau.model_dump())
        db.add(db_ouvrage_eau)
        db.commit()
        db.refresh(db_ouvrage_eau)
        return db_ouvrage_eau

    @staticmethod
    def update_ouvrage_eau(db: Session, recensement_id: int, type_ouvrage_id: int, ouvrage_eau_update: OuvrageEauUpdate) -> OuvrageEau:
        logger.info(f"Updating ouvrage_eau id={recensement_id}")
        db_ouvrage_eau = db.query(OuvrageEau).filter(OuvrageEau.recensement_id == recensement_id, OuvrageEau.type_ouvrage_id == type_ouvrage_id).first()
        if db_ouvrage_eau:
            for key, value in ouvrage_eau_update.model_dump(exclude_unset=True).items():
                setattr(db_ouvrage_eau, key, value)
            db.commit()
            db.refresh(db_ouvrage_eau)
        return db_ouvrage_eau

    @staticmethod
    def delete_ouvrage_eau(db: Session, recensement_id: int, type_ouvrage_id: int):
        logger.info(f"Deleting ouvrage_eau id={recensement_id}")
        db_ouvrage_eau = db.query(OuvrageEau).filter(OuvrageEau.recensement_id == recensement_id, OuvrageEau.type_ouvrage_id == type_ouvrage_id).first()
        if db_ouvrage_eau:
            db.delete(db_ouvrage_eau)
            db.commit()

    @staticmethod
    def get_irrigation(db: Session, recensement_id: int | None = None) -> List[Irrigation]:
        logger.debug(f"DB query: get_irrigation recensement_id={recensement_id}")
        query = db.query(Irrigation)
        if recensement_id is not None:
            query = query.filter(Irrigation.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_irrigation_by_id(db: Session, recensement_id: int, mode_irrigation_id: int) -> Irrigation:
        logger.debug(f"DB query: get_irrigation_by_id id={recensement_id}")
        return db.query(Irrigation).filter(Irrigation.recensement_id == recensement_id, Irrigation.mode_irrigation_id == mode_irrigation_id).first()

    @staticmethod
    def create_irrigation(db: Session, irrigation: IrrigationCreate) -> Irrigation:
        logger.info("Creating irrigation")
        db_irrigation = Irrigation(**irrigation.model_dump())
        db.add(db_irrigation)
        db.commit()
        db.refresh(db_irrigation)
        return db_irrigation

    @staticmethod
    def update_irrigation(db: Session, recensement_id: int, mode_irrigation_id: int, irrigation_update: IrrigationUpdate) -> Irrigation:
        logger.info(f"Updating irrigation id={recensement_id}")
        db_irrigation = db.query(Irrigation).filter(Irrigation.recensement_id == recensement_id, Irrigation.mode_irrigation_id == mode_irrigation_id).first()
        if db_irrigation:
            for key, value in irrigation_update.model_dump(exclude_unset=True).items():
                setattr(db_irrigation, key, value)
            db.commit()
            db.refresh(db_irrigation)
        return db_irrigation

    @staticmethod
    def delete_irrigation(db: Session, recensement_id: int, mode_irrigation_id: int):
        logger.info(f"Deleting irrigation id={recensement_id}")
        db_irrigation = db.query(Irrigation).filter(Irrigation.recensement_id == recensement_id, Irrigation.mode_irrigation_id == mode_irrigation_id).first()
        if db_irrigation:
            db.delete(db_irrigation)
            db.commit()

    @staticmethod
    def get_intrants(db: Session, recensement_id: int | None = None) -> List[Intrant]:
        logger.debug(f"DB query: get_intrants recensement_id={recensement_id}")
        query = db.query(Intrant)
        if recensement_id is not None:
            query = query.filter(Intrant.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_intrant_by_id(db: Session, recensement_id: int) -> Intrant:
        logger.debug(f"DB query: get_intrant_by_id id={recensement_id}")
        return db.query(Intrant).filter(Intrant.recensement_id == recensement_id).first()

    @staticmethod
    def create_intrant(db: Session, intrant: IntrantCreate) -> Intrant:
        logger.info("Creating intrant")
        db_intrant = Intrant(**intrant.model_dump())
        db.add(db_intrant)
        db.commit()
        db.refresh(db_intrant)
        return db_intrant

    @staticmethod
    def update_intrant(db: Session, recensement_id: int, intrant_update: IntrantUpdate) -> Intrant:
        logger.info(f"Updating intrant id={recensement_id}")
        db_intrant = db.query(Intrant).filter(Intrant.recensement_id == recensement_id).first()
        if db_intrant:
            for key, value in intrant_update.model_dump(exclude_unset=True).items():
                setattr(db_intrant, key, value)
            db.commit()
            db.refresh(db_intrant)
        return db_intrant

    @staticmethod
    def delete_intrant(db: Session, recensement_id: int):
        logger.info(f"Deleting intrant id={recensement_id}")
        db_intrant = db.query(Intrant).filter(Intrant.recensement_id == recensement_id).first()
        if db_intrant:
            db.delete(db_intrant)
            db.commit()