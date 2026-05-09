import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.categorie_culture import CategorieCulture
from app.schemas.references.categorie_culture import CategorieCultureCreate, CategorieCultureUpdate


logger = logging.getLogger(__name__)

class CategorieCultureService:
    @staticmethod
    def get_categorie_cultures(db: Session, skip: int = 0, limit: int = 100) -> List[CategorieCulture]:
        logger.debug(f"DB query: get_categorie_cultures")
        return db.query(CategorieCulture).offset(skip).limit(limit).all()

    @staticmethod
    def get_categorie_culture(db: Session, categorie_culture_id: int) -> Optional[CategorieCulture]:
        logger.debug(f"DB query: get_categorie_culture id={categorie_culture_id}")
        return db.query(CategorieCulture).filter(CategorieCulture.id == categorie_culture_id).first()

    @staticmethod
    def create_categorie_culture(db: Session, categorie_culture: CategorieCultureCreate) -> CategorieCulture:
        logger.info("Creating categorie_culture")
        db_categorie_culture = CategorieCulture(**categorie_culture.model_dump())
        db.add(db_categorie_culture)
        db.commit()
        db.refresh(db_categorie_culture)
        return db_categorie_culture

    @staticmethod
    def update_categorie_culture(db: Session, categorie_culture_id: int, categorie_culture_update: CategorieCultureUpdate) -> Optional[CategorieCulture]:
        logger.info(f"Updating categorie_culture id={categorie_culture_id}")
        db_categorie_culture = db.query(CategorieCulture).filter(CategorieCulture.id == categorie_culture_id).first()
        if db_categorie_culture:
            update_data = categorie_culture_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_categorie_culture, field, value)
            db.commit()
            db.refresh(db_categorie_culture)
        return db_categorie_culture

    @staticmethod
    def delete_categorie_culture(db: Session, categorie_culture_id: int) -> bool:
        logger.info(f"Deleting categorie_culture id={categorie_culture_id}")
        db_categorie_culture = db.query(CategorieCulture).filter(CategorieCulture.id == categorie_culture_id).first()
        if db_categorie_culture:
            db.delete(db_categorie_culture)
            db.commit()
            return True
        return False
