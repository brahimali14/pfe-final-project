import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_travail import TypeTravail, TypeTravailCreate, TypeTravailUpdate
from app.services.references.type_travail_service import TypeTravailService

router = APIRouter(prefix="/type_travails", tags=["type_travails"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeTravail])
def get_type_travails(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_travails")
    type_travails = TypeTravailService.get_type_travails(db, skip=skip, limit=limit)
    return type_travails


@router.get("/{type_travail_id}", response_model=TypeTravail)
def get_type_travail(type_travail_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_travail")
    db_type_travail = TypeTravailService.get_type_travail(db, type_travail_id=type_travail_id)
    if db_type_travail is None:
        raise HTTPException(status_code=404, detail="TypeTravail not found")
    return db_type_travail


@router.post("/", response_model=TypeTravail)
def create_type_travail(type_travail: TypeTravailCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_travail")
    return TypeTravailService.create_type_travail(db=db, type_travail=type_travail)


@router.put("/{type_travail_id}", response_model=TypeTravail)
def update_type_travail(type_travail_id: int, type_travail: TypeTravailUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_travail")
    db_type_travail = TypeTravailService.update_type_travail(db, type_travail_id=type_travail_id, type_travail_update=type_travail)
    if db_type_travail is None:
        raise HTTPException(status_code=404, detail="TypeTravail not found")
    return db_type_travail


@router.delete("/{type_travail_id}")
def delete_type_travail(type_travail_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_travail")
    success = TypeTravailService.delete_type_travail(db, type_travail_id=type_travail_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeTravail not found")
    return {"message": "TypeTravail deleted successfully"}
