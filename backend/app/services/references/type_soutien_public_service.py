import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.references.type_soutien_public import TypeSoutienPublic
from app.schemas.references.type_soutien_public_schema import TypeSoutienPublicCreate, TypeSoutienPublicUpdate

logger = logging.getLogger(__name__)

class TypeSoutienPublicService:
    @staticmethod
    def get_type_soutien_publics(db: Session) -> List[TypeSoutienPublic]:
        logger.debug(f"DB query: get_type_soutien_publics")
        return db.query(TypeSoutienPublic).all()

    @staticmethod
    def get_type_soutien_public_by_id(db: Session, type_soutien_public_id: int) -> TypeSoutienPublic:
        logger.debug(f"DB query: get_type_soutien_public_by_id id={type_soutien_public_id}")
        return db.query(TypeSoutienPublic).filter(TypeSoutienPublic.id == type_soutien_public_id).first()

    @staticmethod
    def create_type_soutien_public(db: Session, type_soutien_public: TypeSoutienPublicCreate) -> TypeSoutienPublic:
        logger.info("Creating type_soutien_public")
        db_type_soutien_public = TypeSoutienPublic(**type_soutien_public.model_dump())
        db.add(db_type_soutien_public)
        db.commit()
        db.refresh(db_type_soutien_public)
        return db_type_soutien_public

    @staticmethod
    def update_type_soutien_public(db: Session, type_soutien_public_id: int, type_soutien_public_update: TypeSoutienPublicUpdate) -> TypeSoutienPublic:
        logger.info(f"Updating type_soutien_public id={type_soutien_public_id}")
        db_type_soutien_public = db.query(TypeSoutienPublic).filter(TypeSoutienPublic.id == type_soutien_public_id).first()
        if db_type_soutien_public:
            for key, value in type_soutien_public_update.model_dump(exclude_unset=True).items():
                setattr(db_type_soutien_public, key, value)
            db.commit()
            db.refresh(db_type_soutien_public)
        return db_type_soutien_public

    @staticmethod
    def delete_type_soutien_public(db: Session, type_soutien_public_id: int):
        logger.info(f"Deleting type_soutien_public id={type_soutien_public_id}")
        db_type_soutien_public = db.query(TypeSoutienPublic).filter(TypeSoutienPublic.id == type_soutien_public_id).first()
        if db_type_soutien_public:
            db.delete(db_type_soutien_public)
            db.commit()