import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.statut_juridique import StatutJuridique
from app.schemas.references.statut_juridique import StatutJuridiqueCreate, StatutJuridiqueUpdate


logger = logging.getLogger(__name__)

class StatutJuridiqueService:
    @staticmethod
    def get_statut_juridiques(db: Session, skip: int = 0, limit: int = 100) -> List[StatutJuridique]:
        logger.debug(f"DB query: get_statut_juridiques")
        return db.query(StatutJuridique).offset(skip).limit(limit).all()

    @staticmethod
    def get_statut_juridique(db: Session, statut_juridique_id: int) -> Optional[StatutJuridique]:
        logger.debug(f"DB query: get_statut_juridique id={statut_juridique_id}")
        return db.query(StatutJuridique).filter(StatutJuridique.id == statut_juridique_id).first()

    @staticmethod
    def create_statut_juridique(db: Session, statut_juridique: StatutJuridiqueCreate) -> StatutJuridique:
        logger.info("Creating statut_juridique")
        db_statut_juridique = StatutJuridique(**statut_juridique.model_dump())
        db.add(db_statut_juridique)
        db.commit()
        db.refresh(db_statut_juridique)
        return db_statut_juridique

    @staticmethod
    def update_statut_juridique(db: Session, statut_juridique_id: int, statut_juridique_update: StatutJuridiqueUpdate) -> Optional[StatutJuridique]:
        logger.info(f"Updating statut_juridique id={statut_juridique_id}")
        db_statut_juridique = db.query(StatutJuridique).filter(StatutJuridique.id == statut_juridique_id).first()
        if db_statut_juridique:
            update_data = statut_juridique_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_statut_juridique, field, value)
            db.commit()
            db.refresh(db_statut_juridique)
        return db_statut_juridique

    @staticmethod
    def delete_statut_juridique(db: Session, statut_juridique_id: int) -> bool:
        logger.info(f"Deleting statut_juridique id={statut_juridique_id}")
        db_statut_juridique = db.query(StatutJuridique).filter(StatutJuridique.id == statut_juridique_id).first()
        if db_statut_juridique:
            db.delete(db_statut_juridique)
            db.commit()
            return True
        return False
