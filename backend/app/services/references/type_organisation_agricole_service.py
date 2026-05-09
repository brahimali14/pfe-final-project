import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.references.type_organisation_agricole import TypeOrganisationAgricole
from app.schemas.references.type_organisation_agricole_schema import TypeOrganisationAgricoleCreate, TypeOrganisationAgricoleUpdate

logger = logging.getLogger(__name__)

class TypeOrganisationAgricoleService:
    @staticmethod
    def get_type_organisations_agricoles(db: Session) -> List[TypeOrganisationAgricole]:
        logger.debug(f"DB query: get_type_organisations_agricoles")
        return db.query(TypeOrganisationAgricole).all()

    @staticmethod
    def get_type_organisation_agricole_by_id(db: Session, type_organisation_agricole_id: int) -> TypeOrganisationAgricole:
        logger.debug(f"DB query: get_type_organisation_agricole_by_id id={type_organisation_agricole_id}")
        return db.query(TypeOrganisationAgricole).filter(TypeOrganisationAgricole.id == type_organisation_agricole_id).first()

    @staticmethod
    def create_type_organisation_agricole(db: Session, type_organisation_agricole: TypeOrganisationAgricoleCreate) -> TypeOrganisationAgricole:
        logger.info("Creating type_organisation_agricole")
        db_type_organisation_agricole = TypeOrganisationAgricole(**type_organisation_agricole.model_dump())
        db.add(db_type_organisation_agricole)
        db.commit()
        db.refresh(db_type_organisation_agricole)
        return db_type_organisation_agricole

    @staticmethod
    def update_type_organisation_agricole(db: Session, type_organisation_agricole_id: int, type_organisation_agricole_update: TypeOrganisationAgricoleUpdate) -> TypeOrganisationAgricole:
        logger.info(f"Updating type_organisation_agricole id={type_organisation_agricole_id}")
        db_type_organisation_agricole = db.query(TypeOrganisationAgricole).filter(TypeOrganisationAgricole.id == type_organisation_agricole_id).first()
        if db_type_organisation_agricole:
            for key, value in type_organisation_agricole_update.model_dump(exclude_unset=True).items():
                setattr(db_type_organisation_agricole, key, value)
            db.commit()
            db.refresh(db_type_organisation_agricole)
        return db_type_organisation_agricole

    @staticmethod
    def delete_type_organisation_agricole(db: Session, type_organisation_agricole_id: int):
        logger.info(f"Deleting type_organisation_agricole id={type_organisation_agricole_id}")
        db_type_organisation_agricole = db.query(TypeOrganisationAgricole).filter(TypeOrganisationAgricole.id == type_organisation_agricole_id).first()
        if db_type_organisation_agricole:
            db.delete(db_type_organisation_agricole)
            db.commit()