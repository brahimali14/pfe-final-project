import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.categorie_bovin import CategorieBovin
from app.schemas.references.categorie_bovin import CategorieBovinCreate, CategorieBovinUpdate


logger = logging.getLogger(__name__)

class CategorieBovinService:
    @staticmethod
    def get_categorie_bovins(db: Session, skip: int = 0, limit: int = 100) -> List[CategorieBovin]:
        logger.debug(f"DB query: get_categorie_bovins")
        return db.query(CategorieBovin).offset(skip).limit(limit).all()

    @staticmethod
    def get_categorie_bovin(db: Session, categorie_bovin_id: int) -> Optional[CategorieBovin]:
        logger.debug(f"DB query: get_categorie_bovin id={categorie_bovin_id}")
        return db.query(CategorieBovin).filter(CategorieBovin.id == categorie_bovin_id).first()

    @staticmethod
    def create_categorie_bovin(db: Session, categorie_bovin: CategorieBovinCreate) -> CategorieBovin:
        logger.info("Creating categorie_bovin")
        db_categorie_bovin = CategorieBovin(**categorie_bovin.model_dump())
        db.add(db_categorie_bovin)
        db.commit()
        db.refresh(db_categorie_bovin)
        return db_categorie_bovin

    @staticmethod
    def update_categorie_bovin(db: Session, categorie_bovin_id: int, categorie_bovin_update: CategorieBovinUpdate) -> Optional[CategorieBovin]:
        logger.info(f"Updating categorie_bovin id={categorie_bovin_id}")
        db_categorie_bovin = db.query(CategorieBovin).filter(CategorieBovin.id == categorie_bovin_id).first()
        if db_categorie_bovin:
            update_data = categorie_bovin_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_categorie_bovin, field, value)
            db.commit()
            db.refresh(db_categorie_bovin)
        return db_categorie_bovin

    @staticmethod
    def delete_categorie_bovin(db: Session, categorie_bovin_id: int) -> bool:
        logger.info(f"Deleting categorie_bovin id={categorie_bovin_id}")
        db_categorie_bovin = db.query(CategorieBovin).filter(CategorieBovin.id == categorie_bovin_id).first()
        if db_categorie_bovin:
            db.delete(db_categorie_bovin)
            db.commit()
            return True
        return False
