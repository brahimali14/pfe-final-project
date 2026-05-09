import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.recensements.cheptel import Cheptel, Bovin, Aviculture, Apiculture
from app.schemas.recensements.cheptel_schema import CheptelCreate, CheptelUpdate, BovinCreate, BovinUpdate, AvicultureCreate, AvicultureUpdate, ApicultureCreate, ApicultureUpdate

logger = logging.getLogger(__name__)

class CheptelService:
    @staticmethod
    def get_cheptel(db: Session, recensement_id: int | None = None) -> List[Cheptel]:
        logger.debug(f"DB query: get_cheptel recensement_id={recensement_id}")
        query = db.query(Cheptel)
        if recensement_id is not None:
            query = query.filter(Cheptel.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_cheptel_by_id(db: Session, recensement_id: int, animal_type_id: int) -> Cheptel:
        logger.debug(f"DB query: get_cheptel_by_id id={recensement_id}")
        return db.query(Cheptel).filter(Cheptel.recensement_id == recensement_id, Cheptel.animal_type_id == animal_type_id).first()

    @staticmethod
    def create_cheptel(db: Session, cheptel: CheptelCreate) -> Cheptel:
        logger.info("Creating cheptel")
        db_cheptel = Cheptel(**cheptel.model_dump())
        db.add(db_cheptel)
        db.commit()
        db.refresh(db_cheptel)
        return db_cheptel

    @staticmethod
    def update_cheptel(db: Session, recensement_id: int, animal_type_id: int, cheptel_update: CheptelUpdate) -> Cheptel:
        logger.info(f"Updating cheptel id={recensement_id}")
        db_cheptel = db.query(Cheptel).filter(Cheptel.recensement_id == recensement_id, Cheptel.animal_type_id == animal_type_id).first()
        if db_cheptel:
            for key, value in cheptel_update.model_dump(exclude_unset=True).items():
                setattr(db_cheptel, key, value)
            db.commit()
            db.refresh(db_cheptel)
        return db_cheptel

    @staticmethod
    def delete_cheptel(db: Session, recensement_id: int, animal_type_id: int):
        logger.info(f"Deleting cheptel id={recensement_id}")
        db_cheptel = db.query(Cheptel).filter(Cheptel.recensement_id == recensement_id, Cheptel.animal_type_id == animal_type_id).first()
        if db_cheptel:
            db.delete(db_cheptel)
            db.commit()

    @staticmethod
    def get_bovins(db: Session, recensement_id: int | None = None) -> List[Bovin]:
        logger.debug(f"DB query: get_bovins recensement_id={recensement_id}")
        query = db.query(Bovin)
        if recensement_id is not None:
            query = query.filter(Bovin.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_bovin_by_id(db: Session, recensement_id: int, categorie_bovin_id: int) -> Bovin:
        logger.debug(f"DB query: get_bovin_by_id id={recensement_id}")
        return db.query(Bovin).filter(Bovin.recensement_id == recensement_id, Bovin.categorie_bovin_id == categorie_bovin_id).first()

    @staticmethod
    def create_bovin(db: Session, bovin: BovinCreate) -> Bovin:
        logger.info("Creating bovin")
        db_bovin = Bovin(**bovin.model_dump())
        db.add(db_bovin)
        db.commit()
        db.refresh(db_bovin)
        return db_bovin

    @staticmethod
    def update_bovin(db: Session, recensement_id: int, categorie_bovin_id: int, bovin_update: BovinUpdate) -> Bovin:
        logger.info(f"Updating bovin id={recensement_id}")
        db_bovin = db.query(Bovin).filter(Bovin.recensement_id == recensement_id, Bovin.categorie_bovin_id == categorie_bovin_id).first()
        if db_bovin:
            for key, value in bovin_update.model_dump(exclude_unset=True).items():
                setattr(db_bovin, key, value)
            db.commit()
            db.refresh(db_bovin)
        return db_bovin

    @staticmethod
    def delete_bovin(db: Session, recensement_id: int, categorie_bovin_id: int):
        logger.info(f"Deleting bovin id={recensement_id}")
        db_bovin = db.query(Bovin).filter(Bovin.recensement_id == recensement_id, Bovin.categorie_bovin_id == categorie_bovin_id).first()
        if db_bovin:
            db.delete(db_bovin)
            db.commit()

    @staticmethod
    def get_aviculture(db: Session, recensement_id: int | None = None) -> List[Aviculture]:
        logger.debug(f"DB query: get_aviculture recensement_id={recensement_id}")
        query = db.query(Aviculture)
        if recensement_id is not None:
            query = query.filter(Aviculture.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_aviculture_by_id(db: Session, recensement_id: int, type_aviculture_id: int) -> Aviculture:
        logger.debug(f"DB query: get_aviculture_by_id id={recensement_id}")
        return db.query(Aviculture).filter(Aviculture.recensement_id == recensement_id, Aviculture.type_aviculture_id == type_aviculture_id).first()

    @staticmethod
    def create_aviculture(db: Session, aviculture: AvicultureCreate) -> Aviculture:
        logger.info("Creating aviculture")
        db_aviculture = Aviculture(**aviculture.model_dump())
        db.add(db_aviculture)
        db.commit()
        db.refresh(db_aviculture)
        return db_aviculture

    @staticmethod
    def update_aviculture(db: Session, recensement_id: int, type_aviculture_id: int, aviculture_update: AvicultureUpdate) -> Aviculture:
        logger.info(f"Updating aviculture id={recensement_id}")
        db_aviculture = db.query(Aviculture).filter(Aviculture.recensement_id == recensement_id, Aviculture.type_aviculture_id == type_aviculture_id).first()
        if db_aviculture:
            for key, value in aviculture_update.model_dump(exclude_unset=True).items():
                setattr(db_aviculture, key, value)
            db.commit()
            db.refresh(db_aviculture)
        return db_aviculture

    @staticmethod
    def delete_aviculture(db: Session, recensement_id: int, type_aviculture_id: int):
        logger.info(f"Deleting aviculture id={recensement_id}")
        db_aviculture = db.query(Aviculture).filter(Aviculture.recensement_id == recensement_id, Aviculture.type_aviculture_id == type_aviculture_id).first()
        if db_aviculture:
            db.delete(db_aviculture)
            db.commit()

    @staticmethod
    def get_apiculture(db: Session, recensement_id: int | None = None) -> List[Apiculture]:
        logger.debug(f"DB query: get_apiculture recensement_id={recensement_id}")
        query = db.query(Apiculture)
        if recensement_id is not None:
            query = query.filter(Apiculture.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_apiculture_by_id(db: Session, recensement_id: int, type_ruche_id: int) -> Apiculture:
        logger.debug(f"DB query: get_apiculture_by_id id={recensement_id}")
        return db.query(Apiculture).filter(Apiculture.recensement_id == recensement_id, Apiculture.type_ruche_id == type_ruche_id).first()

    @staticmethod
    def create_apiculture(db: Session, apiculture: ApicultureCreate) -> Apiculture:
        logger.info("Creating apiculture")
        db_apiculture = Apiculture(**apiculture.model_dump())
        db.add(db_apiculture)
        db.commit()
        db.refresh(db_apiculture)
        return db_apiculture

    @staticmethod
    def update_apiculture(db: Session, recensement_id: int, type_ruche_id: int, apiculture_update: ApicultureUpdate) -> Apiculture:
        logger.info(f"Updating apiculture id={recensement_id}")
        db_apiculture = db.query(Apiculture).filter(Apiculture.recensement_id == recensement_id, Apiculture.type_ruche_id == type_ruche_id).first()
        if db_apiculture:
            for key, value in apiculture_update.model_dump(exclude_unset=True).items():
                setattr(db_apiculture, key, value)
            db.commit()
            db.refresh(db_apiculture)
        return db_apiculture

    @staticmethod
    def delete_apiculture(db: Session, recensement_id: int, type_ruche_id: int):
        logger.info(f"Deleting apiculture id={recensement_id}")
        db_apiculture = db.query(Apiculture).filter(Apiculture.recensement_id == recensement_id, Apiculture.type_ruche_id == type_ruche_id).first()
        if db_apiculture:
            db.delete(db_apiculture)
            db.commit()