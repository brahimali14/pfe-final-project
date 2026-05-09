import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_assurance import TypeAssurance
from app.schemas.references.type_assurance import TypeAssuranceCreate, TypeAssuranceUpdate


logger = logging.getLogger(__name__)

class TypeAssuranceService:
    @staticmethod
    def get_type_assurances(db: Session, skip: int = 0, limit: int = 100) -> List[TypeAssurance]:
        logger.debug(f"DB query: get_type_assurances")
        return db.query(TypeAssurance).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_assurance(db: Session, type_assurance_id: int) -> Optional[TypeAssurance]:
        logger.debug(f"DB query: get_type_assurance id={type_assurance_id}")
        return db.query(TypeAssurance).filter(TypeAssurance.id == type_assurance_id).first()

    @staticmethod
    def create_type_assurance(db: Session, type_assurance: TypeAssuranceCreate) -> TypeAssurance:
        logger.info("Creating type_assurance")
        db_type_assurance = TypeAssurance(**type_assurance.model_dump())
        db.add(db_type_assurance)
        db.commit()
        db.refresh(db_type_assurance)
        return db_type_assurance

    @staticmethod
    def update_type_assurance(db: Session, type_assurance_id: int, type_assurance_update: TypeAssuranceUpdate) -> Optional[TypeAssurance]:
        logger.info(f"Updating type_assurance id={type_assurance_id}")
        db_type_assurance = db.query(TypeAssurance).filter(TypeAssurance.id == type_assurance_id).first()
        if db_type_assurance:
            update_data = type_assurance_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_assurance, field, value)
            db.commit()
            db.refresh(db_type_assurance)
        return db_type_assurance

    @staticmethod
    def delete_type_assurance(db: Session, type_assurance_id: int) -> bool:
        logger.info(f"Deleting type_assurance id={type_assurance_id}")
        db_type_assurance = db.query(TypeAssurance).filter(TypeAssurance.id == type_assurance_id).first()
        if db_type_assurance:
            db.delete(db_type_assurance)
            db.commit()
            return True
        return False
