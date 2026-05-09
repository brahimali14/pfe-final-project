import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.statut_juridique import StatutJuridique, StatutJuridiqueCreate, StatutJuridiqueUpdate
from app.services.references.statut_juridique_service import StatutJuridiqueService

router = APIRouter(prefix="/statut_juridiques", tags=["statut_juridiques"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[StatutJuridique])
def get_statut_juridiques(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_statut_juridiques")
    statut_juridiques = StatutJuridiqueService.get_statut_juridiques(db, skip=skip, limit=limit)
    return statut_juridiques


@router.get("/{statut_juridique_id}", response_model=StatutJuridique)
def get_statut_juridique(statut_juridique_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_statut_juridique")
    db_statut_juridique = StatutJuridiqueService.get_statut_juridique(db, statut_juridique_id=statut_juridique_id)
    if db_statut_juridique is None:
        raise HTTPException(status_code=404, detail="StatutJuridique not found")
    return db_statut_juridique


@router.post("/", response_model=StatutJuridique)
def create_statut_juridique(statut_juridique: StatutJuridiqueCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_statut_juridique")
    return StatutJuridiqueService.create_statut_juridique(db=db, statut_juridique=statut_juridique)


@router.put("/{statut_juridique_id}", response_model=StatutJuridique)
def update_statut_juridique(statut_juridique_id: int, statut_juridique: StatutJuridiqueUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_statut_juridique")
    db_statut_juridique = StatutJuridiqueService.update_statut_juridique(db, statut_juridique_id=statut_juridique_id, statut_juridique_update=statut_juridique)
    if db_statut_juridique is None:
        raise HTTPException(status_code=404, detail="StatutJuridique not found")
    return db_statut_juridique


@router.delete("/{statut_juridique_id}")
def delete_statut_juridique(statut_juridique_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_statut_juridique")
    success = StatutJuridiqueService.delete_statut_juridique(db, statut_juridique_id=statut_juridique_id)
    if not success:
        raise HTTPException(status_code=404, detail="StatutJuridique not found")
    return {"message": "StatutJuridique deleted successfully"}
