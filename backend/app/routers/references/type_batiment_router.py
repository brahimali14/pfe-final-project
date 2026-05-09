import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_batiment import TypeBatiment, TypeBatimentCreate, TypeBatimentUpdate
from app.services.references.type_batiment_service import TypeBatimentService

router = APIRouter(prefix="/type_batiments", tags=["type_batiments"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeBatiment])
def get_type_batiments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_batiments")
    type_batiments = TypeBatimentService.get_type_batiments(db, skip=skip, limit=limit)
    return type_batiments


@router.get("/{type_batiment_id}", response_model=TypeBatiment)
def get_type_batiment(type_batiment_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_batiment")
    db_type_batiment = TypeBatimentService.get_type_batiment(db, type_batiment_id=type_batiment_id)
    if db_type_batiment is None:
        raise HTTPException(status_code=404, detail="TypeBatiment not found")
    return db_type_batiment


@router.post("/", response_model=TypeBatiment)
def create_type_batiment(type_batiment: TypeBatimentCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_batiment")
    return TypeBatimentService.create_type_batiment(db=db, type_batiment=type_batiment)


@router.put("/{type_batiment_id}", response_model=TypeBatiment)
def update_type_batiment(type_batiment_id: int, type_batiment: TypeBatimentUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_batiment")
    db_type_batiment = TypeBatimentService.update_type_batiment(db, type_batiment_id=type_batiment_id, type_batiment_update=type_batiment)
    if db_type_batiment is None:
        raise HTTPException(status_code=404, detail="TypeBatiment not found")
    return db_type_batiment


@router.delete("/{type_batiment_id}")
def delete_type_batiment(type_batiment_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_batiment")
    success = TypeBatimentService.delete_type_batiment(db, type_batiment_id=type_batiment_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeBatiment not found")
    return {"message": "TypeBatiment deleted successfully"}
