import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.recensements.assurances import AssuranceAgricole
from app.schemas.recensements.assurances_schema import AssuranceAgricoleCreate, AssuranceAgricoleUpdate

logger = logging.getLogger(__name__)

class AssurancesService:
    @staticmethod
    def get_assurances_agricoles(db: Session, recensement_id: int | None = None) -> List[AssuranceAgricole]:
        logger.debug(f"DB query: get_assurances_agricoles recensement_id={recensement_id}")
        query = db.query(AssuranceAgricole)
        if recensement_id is not None:
            query = query.filter(AssuranceAgricole.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_assurance_agricole_by_id(db: Session, recensement_id: int, type_assurance_id: int) -> AssuranceAgricole:
        logger.debug(f"DB query: get_assurance_agricole_by_id id={recensement_id}")
        return db.query(AssuranceAgricole).filter(AssuranceAgricole.recensement_id == recensement_id, AssuranceAgricole.type_assurance_id == type_assurance_id).first()

    @staticmethod
    def create_assurance_agricole(db: Session, assurance_agricole: AssuranceAgricoleCreate) -> AssuranceAgricole:
        logger.info("Creating assurance_agricole")
        db_assurance_agricole = AssuranceAgricole(**assurance_agricole.model_dump())
        db.add(db_assurance_agricole)
        db.commit()
        db.refresh(db_assurance_agricole)
        return db_assurance_agricole

    @staticmethod
    def update_assurance_agricole(db: Session, recensement_id: int, type_assurance_id: int, assurance_agricole_update: AssuranceAgricoleUpdate) -> AssuranceAgricole:
        logger.info(f"Updating assurance_agricole id={recensement_id}")
        db_assurance_agricole = db.query(AssuranceAgricole).filter(AssuranceAgricole.recensement_id == recensement_id, AssuranceAgricole.type_assurance_id == type_assurance_id).first()
        if db_assurance_agricole:
            for key, value in assurance_agricole_update.model_dump(exclude_unset=True).items():
                setattr(db_assurance_agricole, key, value)
            db.commit()
            db.refresh(db_assurance_agricole)
        return db_assurance_agricole

    @staticmethod
    def delete_assurance_agricole(db: Session, recensement_id: int, type_assurance_id: int):
        logger.info(f"Deleting assurance_agricole id={recensement_id}")
        db_assurance_agricole = db.query(AssuranceAgricole).filter(AssuranceAgricole.recensement_id == recensement_id, AssuranceAgricole.type_assurance_id == type_assurance_id).first()
        if db_assurance_agricole:
            db.delete(db_assurance_agricole)
            db.commit()