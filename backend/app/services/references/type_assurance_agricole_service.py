import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.references.type_assurance_agricole import TypeAssuranceAgricole
from app.schemas.references.type_assurance_agricole_schema import TypeAssuranceAgricoleCreate, TypeAssuranceAgricoleUpdate

logger = logging.getLogger(__name__)

class TypeAssuranceAgricoleService:
    @staticmethod
    def get_type_assurances_agricoles(db: Session) -> List[TypeAssuranceAgricole]:
        logger.debug(f"DB query: get_type_assurances_agricoles")
        return db.query(TypeAssuranceAgricole).all()

    @staticmethod
    def get_type_assurance_agricole_by_id(db: Session, type_assurance_agricole_id: int) -> TypeAssuranceAgricole:
        logger.debug(f"DB query: get_type_assurance_agricole_by_id id={type_assurance_agricole_id}")
        return db.query(TypeAssuranceAgricole).filter(TypeAssuranceAgricole.id == type_assurance_agricole_id).first()

    @staticmethod
    def create_type_assurance_agricole(db: Session, type_assurance_agricole: TypeAssuranceAgricoleCreate) -> TypeAssuranceAgricole:
        logger.info("Creating type_assurance_agricole")
        db_type_assurance_agricole = TypeAssuranceAgricole(**type_assurance_agricole.model_dump())
        db.add(db_type_assurance_agricole)
        db.commit()
        db.refresh(db_type_assurance_agricole)
        return db_type_assurance_agricole

    @staticmethod
    def update_type_assurance_agricole(db: Session, type_assurance_agricole_id: int, type_assurance_agricole_update: TypeAssuranceAgricoleUpdate) -> TypeAssuranceAgricole:
        logger.info(f"Updating type_assurance_agricole id={type_assurance_agricole_id}")
        db_type_assurance_agricole = db.query(TypeAssuranceAgricole).filter(TypeAssuranceAgricole.id == type_assurance_agricole_id).first()
        if db_type_assurance_agricole:
            for key, value in type_assurance_agricole_update.model_dump(exclude_unset=True).items():
                setattr(db_type_assurance_agricole, key, value)
            db.commit()
            db.refresh(db_type_assurance_agricole)
        return db_type_assurance_agricole

    @staticmethod
    def delete_type_assurance_agricole(db: Session, type_assurance_agricole_id: int):
        logger.info(f"Deleting type_assurance_agricole id={type_assurance_agricole_id}")
        db_type_assurance_agricole = db.query(TypeAssuranceAgricole).filter(TypeAssuranceAgricole.id == type_assurance_agricole_id).first()
        if db_type_assurance_agricole:
            db.delete(db_type_assurance_agricole)
            db.commit()