import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.source_energie_type import SourceEnergieType
from app.schemas.references.source_energie_type import SourceEnergieTypeCreate, SourceEnergieTypeUpdate


logger = logging.getLogger(__name__)

class SourceEnergieTypeService:
    @staticmethod
    def get_source_energie_types(db: Session, skip: int = 0, limit: int = 100) -> List[SourceEnergieType]:
        logger.debug(f"DB query: get_source_energie_types")
        return db.query(SourceEnergieType).offset(skip).limit(limit).all()

    @staticmethod
    def get_source_energie_type(db: Session, source_energie_type_id: int) -> Optional[SourceEnergieType]:
        logger.debug(f"DB query: get_source_energie_type id={source_energie_type_id}")
        return db.query(SourceEnergieType).filter(SourceEnergieType.id == source_energie_type_id).first()

    @staticmethod
    def create_source_energie_type(db: Session, source_energie_type: SourceEnergieTypeCreate) -> SourceEnergieType:
        logger.info("Creating source_energie_type")
        db_source_energie_type = SourceEnergieType(**source_energie_type.model_dump())
        db.add(db_source_energie_type)
        db.commit()
        db.refresh(db_source_energie_type)
        return db_source_energie_type

    @staticmethod
    def update_source_energie_type(db: Session, source_energie_type_id: int, source_energie_type_update: SourceEnergieTypeUpdate) -> Optional[SourceEnergieType]:
        logger.info(f"Updating source_energie_type id={source_energie_type_id}")
        db_source_energie_type = db.query(SourceEnergieType).filter(SourceEnergieType.id == source_energie_type_id).first()
        if db_source_energie_type:
            update_data = source_energie_type_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_source_energie_type, field, value)
            db.commit()
            db.refresh(db_source_energie_type)
        return db_source_energie_type

    @staticmethod
    def delete_source_energie_type(db: Session, source_energie_type_id: int) -> bool:
        logger.info(f"Deleting source_energie_type id={source_energie_type_id}")
        db_source_energie_type = db.query(SourceEnergieType).filter(SourceEnergieType.id == source_energie_type_id).first()
        if db_source_energie_type:
            db.delete(db_source_energie_type)
            db.commit()
            return True
        return False
