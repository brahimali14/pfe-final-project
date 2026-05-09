import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_telephone import TypeTelephone
from app.schemas.references.type_telephone import TypeTelephoneCreate, TypeTelephoneUpdate


logger = logging.getLogger(__name__)

class TypeTelephoneService:
    @staticmethod
    def get_type_telephones(db: Session, skip: int = 0, limit: int = 100) -> List[TypeTelephone]:
        logger.debug(f"DB query: get_type_telephones")
        return db.query(TypeTelephone).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_telephone(db: Session, type_telephone_id: int) -> Optional[TypeTelephone]:
        logger.debug(f"DB query: get_type_telephone id={type_telephone_id}")
        return db.query(TypeTelephone).filter(TypeTelephone.id == type_telephone_id).first()

    @staticmethod
    def create_type_telephone(db: Session, type_telephone: TypeTelephoneCreate) -> TypeTelephone:
        logger.info("Creating type_telephone")
        db_type_telephone = TypeTelephone(**type_telephone.model_dump())
        db.add(db_type_telephone)
        db.commit()
        db.refresh(db_type_telephone)
        return db_type_telephone

    @staticmethod
    def update_type_telephone(db: Session, type_telephone_id: int, type_telephone_update: TypeTelephoneUpdate) -> Optional[TypeTelephone]:
        logger.info(f"Updating type_telephone id={type_telephone_id}")
        db_type_telephone = db.query(TypeTelephone).filter(TypeTelephone.id == type_telephone_id).first()
        if db_type_telephone:
            update_data = type_telephone_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_telephone, field, value)
            db.commit()
            db.refresh(db_type_telephone)
        return db_type_telephone

    @staticmethod
    def delete_type_telephone(db: Session, type_telephone_id: int) -> bool:
        logger.info(f"Deleting type_telephone id={type_telephone_id}")
        db_type_telephone = db.query(TypeTelephone).filter(TypeTelephone.id == type_telephone_id).first()
        if db_type_telephone:
            db.delete(db_type_telephone)
            db.commit()
            return True
        return False
