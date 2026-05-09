import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.mode_irrigation import ModeIrrigation, ModeIrrigationCreate, ModeIrrigationUpdate
from app.services.references.mode_irrigation_service import ModeIrrigationService

router = APIRouter(prefix="/mode_irrigations", tags=["mode_irrigations"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[ModeIrrigation])
def get_mode_irrigations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_mode_irrigations")
    mode_irrigations = ModeIrrigationService.get_mode_irrigations(db, skip=skip, limit=limit)
    return mode_irrigations


@router.get("/{mode_irrigation_id}", response_model=ModeIrrigation)
def get_mode_irrigation(mode_irrigation_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_mode_irrigation")
    db_mode_irrigation = ModeIrrigationService.get_mode_irrigation(db, mode_irrigation_id=mode_irrigation_id)
    if db_mode_irrigation is None:
        raise HTTPException(status_code=404, detail="ModeIrrigation not found")
    return db_mode_irrigation


@router.post("/", response_model=ModeIrrigation)
def create_mode_irrigation(mode_irrigation: ModeIrrigationCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_mode_irrigation")
    return ModeIrrigationService.create_mode_irrigation(db=db, mode_irrigation=mode_irrigation)


@router.put("/{mode_irrigation_id}", response_model=ModeIrrigation)
def update_mode_irrigation(mode_irrigation_id: int, mode_irrigation: ModeIrrigationUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_mode_irrigation")
    db_mode_irrigation = ModeIrrigationService.update_mode_irrigation(db, mode_irrigation_id=mode_irrigation_id, mode_irrigation_update=mode_irrigation)
    if db_mode_irrigation is None:
        raise HTTPException(status_code=404, detail="ModeIrrigation not found")
    return db_mode_irrigation


@router.delete("/{mode_irrigation_id}")
def delete_mode_irrigation(mode_irrigation_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_mode_irrigation")
    success = ModeIrrigationService.delete_mode_irrigation(db, mode_irrigation_id=mode_irrigation_id)
    if not success:
        raise HTTPException(status_code=404, detail="ModeIrrigation not found")
    return {"message": "ModeIrrigation deleted successfully"}
