import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.recensements.superficie import Superficie
from app.schemas.recensements.superficie_schema import SuperficieCreate, SuperficieUpdate

logger = logging.getLogger(__name__)

class SuperficieService:
    @staticmethod
    def get_superficies(db: Session, recensement_id: int | None = None) -> List[Superficie]:
        logger.debug(f"DB query: get_superficies recensement_id={recensement_id}")
        query = db.query(Superficie)
        if recensement_id is not None:
            query = query.filter(Superficie.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_superficie_by_id(db: Session, recensement_id: int, type_superficie_id: int) -> Superficie:
        logger.debug(f"DB query: get_superficie_by_id id={recensement_id}")
        return db.query(Superficie).filter(Superficie.recensement_id == recensement_id, Superficie.type_superficie_id == type_superficie_id).first()

    @staticmethod
    def create_superficie(db: Session, superficie: SuperficieCreate) -> Superficie:
        logger.info("Creating superficie")
        db_superficie = Superficie(**superficie.model_dump())
        db.add(db_superficie)
        db.commit()
        db.refresh(db_superficie)
        return db_superficie

    @staticmethod
    def update_superficie(db: Session, recensement_id: int, type_superficie_id: int, superficie_update: SuperficieUpdate) -> Superficie:
        logger.info(f"Updating superficie id={recensement_id}")
        db_superficie = db.query(Superficie).filter(Superficie.recensement_id == recensement_id, Superficie.type_superficie_id == type_superficie_id).first()
        if db_superficie:
            for key, value in superficie_update.model_dump(exclude_unset=True).items():
                setattr(db_superficie, key, value)
            db.commit()
            db.refresh(db_superficie)
        return db_superficie

    @staticmethod
    def delete_superficie(db: Session, recensement_id: int, type_superficie_id: int):
        logger.info(f"Deleting superficie id={recensement_id}")
        db_superficie = db.query(Superficie).filter(Superficie.recensement_id == recensement_id, Superficie.type_superficie_id == type_superficie_id).first()
        if db_superficie:
            db.delete(db_superficie)
            db.commit()