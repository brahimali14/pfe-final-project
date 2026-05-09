import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.statut_terre import StatutTerre, StatutTerreCreate, StatutTerreUpdate
from app.services.references.statut_terre_service import StatutTerreService

router = APIRouter(prefix="/statut_terres", tags=["statut_terres"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[StatutTerre])
def get_statut_terres(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_statut_terres")
    statut_terres = StatutTerreService.get_statut_terres(db, skip=skip, limit=limit)
    return statut_terres


@router.get("/{statut_terre_id}", response_model=StatutTerre)
def get_statut_terre(statut_terre_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_statut_terre")
    db_statut_terre = StatutTerreService.get_statut_terre(db, statut_terre_id=statut_terre_id)
    if db_statut_terre is None:
        raise HTTPException(status_code=404, detail="StatutTerre not found")
    return db_statut_terre


@router.post("/", response_model=StatutTerre)
def create_statut_terre(statut_terre: StatutTerreCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_statut_terre")
    return StatutTerreService.create_statut_terre(db=db, statut_terre=statut_terre)


@router.put("/{statut_terre_id}", response_model=StatutTerre)
def update_statut_terre(statut_terre_id: int, statut_terre: StatutTerreUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_statut_terre")
    db_statut_terre = StatutTerreService.update_statut_terre(db, statut_terre_id=statut_terre_id, statut_terre_update=statut_terre)
    if db_statut_terre is None:
        raise HTTPException(status_code=404, detail="StatutTerre not found")
    return db_statut_terre


@router.delete("/{statut_terre_id}")
def delete_statut_terre(statut_terre_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_statut_terre")
    success = StatutTerreService.delete_statut_terre(db, statut_terre_id=statut_terre_id)
    if not success:
        raise HTTPException(status_code=404, detail="StatutTerre not found")
    return {"message": "StatutTerre deleted successfully"}
