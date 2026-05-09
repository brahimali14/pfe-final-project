import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.recensement_status import RecensementStatus, RecensementStatusCreate, RecensementStatusUpdate
from app.services.references.recensement_status_service import RecensementStatusService

router = APIRouter(prefix="/recensement_statuss", tags=["recensement_statuss"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[RecensementStatus])
def get_recensement_statuss(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_recensement_statuss")
    recensement_statuss = RecensementStatusService.get_recensement_statuss(db, skip=skip, limit=limit)
    return recensement_statuss


@router.get("/{recensement_status_id}", response_model=RecensementStatus)
def get_recensement_status(recensement_status_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_recensement_status")
    db_recensement_status = RecensementStatusService.get_recensement_status(db, recensement_status_id=recensement_status_id)
    if db_recensement_status is None:
        raise HTTPException(status_code=404, detail="RecensementStatus not found")
    return db_recensement_status


@router.post("/", response_model=RecensementStatus)
def create_recensement_status(recensement_status: RecensementStatusCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_recensement_status")
    return RecensementStatusService.create_recensement_status(db=db, recensement_status=recensement_status)


@router.put("/{recensement_status_id}", response_model=RecensementStatus)
def update_recensement_status(recensement_status_id: int, recensement_status: RecensementStatusUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_recensement_status")
    db_recensement_status = RecensementStatusService.update_recensement_status(db, recensement_status_id=recensement_status_id, recensement_status_update=recensement_status)
    if db_recensement_status is None:
        raise HTTPException(status_code=404, detail="RecensementStatus not found")
    return db_recensement_status


@router.delete("/{recensement_status_id}")
def delete_recensement_status(recensement_status_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_recensement_status")
    success = RecensementStatusService.delete_recensement_status(db, recensement_status_id=recensement_status_id)
    if not success:
        raise HTTPException(status_code=404, detail="RecensementStatus not found")
    return {"message": "RecensementStatus deleted successfully"}
