import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.mode_stockage_eau import ModeStockageEau, ModeStockageEauCreate, ModeStockageEauUpdate
from app.services.references.mode_stockage_eau_service import ModeStockageEauService

router = APIRouter(prefix="/mode_stockage_eaus", tags=["mode_stockage_eaus"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[ModeStockageEau])
def get_mode_stockage_eaus(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_mode_stockage_eaus")
    mode_stockage_eaus = ModeStockageEauService.get_mode_stockage_eaus(db, skip=skip, limit=limit)
    return mode_stockage_eaus


@router.get("/{mode_stockage_eau_id}", response_model=ModeStockageEau)
def get_mode_stockage_eau(mode_stockage_eau_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_mode_stockage_eau")
    db_mode_stockage_eau = ModeStockageEauService.get_mode_stockage_eau(db, mode_stockage_eau_id=mode_stockage_eau_id)
    if db_mode_stockage_eau is None:
        raise HTTPException(status_code=404, detail="ModeStockageEau not found")
    return db_mode_stockage_eau


@router.post("/", response_model=ModeStockageEau)
def create_mode_stockage_eau(mode_stockage_eau: ModeStockageEauCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_mode_stockage_eau")
    return ModeStockageEauService.create_mode_stockage_eau(db=db, mode_stockage_eau=mode_stockage_eau)


@router.put("/{mode_stockage_eau_id}", response_model=ModeStockageEau)
def update_mode_stockage_eau(mode_stockage_eau_id: int, mode_stockage_eau: ModeStockageEauUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_mode_stockage_eau")
    db_mode_stockage_eau = ModeStockageEauService.update_mode_stockage_eau(db, mode_stockage_eau_id=mode_stockage_eau_id, mode_stockage_eau_update=mode_stockage_eau)
    if db_mode_stockage_eau is None:
        raise HTTPException(status_code=404, detail="ModeStockageEau not found")
    return db_mode_stockage_eau


@router.delete("/{mode_stockage_eau_id}")
def delete_mode_stockage_eau(mode_stockage_eau_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_mode_stockage_eau")
    success = ModeStockageEauService.delete_mode_stockage_eau(db, mode_stockage_eau_id=mode_stockage_eau_id)
    if not success:
        raise HTTPException(status_code=404, detail="ModeStockageEau not found")
    return {"message": "ModeStockageEau deleted successfully"}
