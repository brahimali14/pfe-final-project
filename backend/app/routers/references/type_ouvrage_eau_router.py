import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_ouvrage_eau import TypeOuvrageEau, TypeOuvrageEauCreate, TypeOuvrageEauUpdate
from app.services.references.type_ouvrage_eau_service import TypeOuvrageEauService

router = APIRouter(prefix="/type_ouvrage_eaus", tags=["type_ouvrage_eaus"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeOuvrageEau])
def get_type_ouvrage_eaus(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_ouvrage_eaus")
    type_ouvrage_eaus = TypeOuvrageEauService.get_type_ouvrage_eaus(db, skip=skip, limit=limit)
    return type_ouvrage_eaus


@router.get("/{type_ouvrage_eau_id}", response_model=TypeOuvrageEau)
def get_type_ouvrage_eau(type_ouvrage_eau_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_ouvrage_eau")
    db_type_ouvrage_eau = TypeOuvrageEauService.get_type_ouvrage_eau(db, type_ouvrage_eau_id=type_ouvrage_eau_id)
    if db_type_ouvrage_eau is None:
        raise HTTPException(status_code=404, detail="TypeOuvrageEau not found")
    return db_type_ouvrage_eau


@router.post("/", response_model=TypeOuvrageEau)
def create_type_ouvrage_eau(type_ouvrage_eau: TypeOuvrageEauCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_ouvrage_eau")
    return TypeOuvrageEauService.create_type_ouvrage_eau(db=db, type_ouvrage_eau=type_ouvrage_eau)


@router.put("/{type_ouvrage_eau_id}", response_model=TypeOuvrageEau)
def update_type_ouvrage_eau(type_ouvrage_eau_id: int, type_ouvrage_eau: TypeOuvrageEauUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_ouvrage_eau")
    db_type_ouvrage_eau = TypeOuvrageEauService.update_type_ouvrage_eau(db, type_ouvrage_eau_id=type_ouvrage_eau_id, type_ouvrage_eau_update=type_ouvrage_eau)
    if db_type_ouvrage_eau is None:
        raise HTTPException(status_code=404, detail="TypeOuvrageEau not found")
    return db_type_ouvrage_eau


@router.delete("/{type_ouvrage_eau_id}")
def delete_type_ouvrage_eau(type_ouvrage_eau_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_ouvrage_eau")
    success = TypeOuvrageEauService.delete_type_ouvrage_eau(db, type_ouvrage_eau_id=type_ouvrage_eau_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeOuvrageEau not found")
    return {"message": "TypeOuvrageEau deleted successfully"}
