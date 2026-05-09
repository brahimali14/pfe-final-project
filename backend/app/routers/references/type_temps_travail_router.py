import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_temps_travail import TypeTempsTravail, TypeTempsTravailCreate, TypeTempsTravailUpdate
from app.services.references.type_temps_travail_service import TypeTempsTravailService

router = APIRouter(prefix="/type_temps_travails", tags=["type_temps_travails"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeTempsTravail])
def get_type_temps_travails(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_temps_travails")
    type_temps_travails = TypeTempsTravailService.get_type_temps_travails(db, skip=skip, limit=limit)
    return type_temps_travails


@router.get("/{type_temps_travail_id}", response_model=TypeTempsTravail)
def get_type_temps_travail(type_temps_travail_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_temps_travail")
    db_type_temps_travail = TypeTempsTravailService.get_type_temps_travail(db, type_temps_travail_id=type_temps_travail_id)
    if db_type_temps_travail is None:
        raise HTTPException(status_code=404, detail="TypeTempsTravail not found")
    return db_type_temps_travail


@router.post("/", response_model=TypeTempsTravail)
def create_type_temps_travail(type_temps_travail: TypeTempsTravailCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_temps_travail")
    return TypeTempsTravailService.create_type_temps_travail(db=db, type_temps_travail=type_temps_travail)


@router.put("/{type_temps_travail_id}", response_model=TypeTempsTravail)
def update_type_temps_travail(type_temps_travail_id: int, type_temps_travail: TypeTempsTravailUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_temps_travail")
    db_type_temps_travail = TypeTempsTravailService.update_type_temps_travail(db, type_temps_travail_id=type_temps_travail_id, type_temps_travail_update=type_temps_travail)
    if db_type_temps_travail is None:
        raise HTTPException(status_code=404, detail="TypeTempsTravail not found")
    return db_type_temps_travail


@router.delete("/{type_temps_travail_id}")
def delete_type_temps_travail(type_temps_travail_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_temps_travail")
    success = TypeTempsTravailService.delete_type_temps_travail(db, type_temps_travail_id=type_temps_travail_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeTempsTravail not found")
    return {"message": "TypeTempsTravail deleted successfully"}
