import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.references.type_financement import TypeFinancement
from app.schemas.references.type_financement_schema import TypeFinancementCreate, TypeFinancementUpdate

logger = logging.getLogger(__name__)

class TypeFinancementService:
    @staticmethod
    def get_type_financements(db: Session) -> List[TypeFinancement]:
        logger.debug(f"DB query: get_type_financements")
        return db.query(TypeFinancement).all()

    @staticmethod
    def get_type_financement_by_id(db: Session, type_financement_id: int) -> TypeFinancement:
        logger.debug(f"DB query: get_type_financement_by_id id={type_financement_id}")
        return db.query(TypeFinancement).filter(TypeFinancement.id == type_financement_id).first()

    @staticmethod
    def create_type_financement(db: Session, type_financement: TypeFinancementCreate) -> TypeFinancement:
        logger.info("Creating type_financement")
        db_type_financement = TypeFinancement(**type_financement.model_dump())
        db.add(db_type_financement)
        db.commit()
        db.refresh(db_type_financement)
        return db_type_financement

    @staticmethod
    def update_type_financement(db: Session, type_financement_id: int, type_financement_update: TypeFinancementUpdate) -> TypeFinancement:
        logger.info(f"Updating type_financement id={type_financement_id}")
        db_type_financement = db.query(TypeFinancement).filter(TypeFinancement.id == type_financement_id).first()
        if db_type_financement:
            for key, value in type_financement_update.model_dump(exclude_unset=True).items():
                setattr(db_type_financement, key, value)
            db.commit()
            db.refresh(db_type_financement)
        return db_type_financement

    @staticmethod
    def delete_type_financement(db: Session, type_financement_id: int):
        logger.info(f"Deleting type_financement id={type_financement_id}")
        db_type_financement = db.query(TypeFinancement).filter(TypeFinancement.id == type_financement_id).first()
        if db_type_financement:
            db.delete(db_type_financement)
            db.commit()