import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.categorie_batiment import CategorieBatiment
from app.schemas.references.categorie_batiment import CategorieBatimentCreate, CategorieBatimentUpdate


logger = logging.getLogger(__name__)

class CategorieBatimentService:
    @staticmethod
    def get_categorie_batiments(db: Session, skip: int = 0, limit: int = 100) -> List[CategorieBatiment]:
        logger.debug(f"DB query: get_categorie_batiments")
        return db.query(CategorieBatiment).offset(skip).limit(limit).all()

    @staticmethod
    def get_categorie_batiment(db: Session, categorie_batiment_id: int) -> Optional[CategorieBatiment]:
        logger.debug(f"DB query: get_categorie_batiment id={categorie_batiment_id}")
        return db.query(CategorieBatiment).filter(CategorieBatiment.id == categorie_batiment_id).first()

    @staticmethod
    def create_categorie_batiment(db: Session, categorie_batiment: CategorieBatimentCreate) -> CategorieBatiment:
        logger.info("Creating categorie_batiment")
        db_categorie_batiment = CategorieBatiment(**categorie_batiment.model_dump())
        db.add(db_categorie_batiment)
        db.commit()
        db.refresh(db_categorie_batiment)
        return db_categorie_batiment

    @staticmethod
    def update_categorie_batiment(db: Session, categorie_batiment_id: int, categorie_batiment_update: CategorieBatimentUpdate) -> Optional[CategorieBatiment]:
        logger.info(f"Updating categorie_batiment id={categorie_batiment_id}")
        db_categorie_batiment = db.query(CategorieBatiment).filter(CategorieBatiment.id == categorie_batiment_id).first()
        if db_categorie_batiment:
            update_data = categorie_batiment_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_categorie_batiment, field, value)
            db.commit()
            db.refresh(db_categorie_batiment)
        return db_categorie_batiment

    @staticmethod
    def delete_categorie_batiment(db: Session, categorie_batiment_id: int) -> bool:
        logger.info(f"Deleting categorie_batiment id={categorie_batiment_id}")
        db_categorie_batiment = db.query(CategorieBatiment).filter(CategorieBatiment.id == categorie_batiment_id).first()
        if db_categorie_batiment:
            db.delete(db_categorie_batiment)
            db.commit()
            return True
        return False
