import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_superficie import TypeSuperficie, TypeSuperficieCreate, TypeSuperficieUpdate
from app.services.references.type_superficie_service import TypeSuperficieService

router = APIRouter(prefix="/type_superficies", tags=["type_superficies"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeSuperficie])
def get_type_superficies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_superficies")
    type_superficies = TypeSuperficieService.get_type_superficies(db, skip=skip, limit=limit)
    return type_superficies


@router.get("/{type_superficie_id}", response_model=TypeSuperficie)
def get_type_superficie(type_superficie_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_superficie")
    db_type_superficie = TypeSuperficieService.get_type_superficie(db, type_superficie_id=type_superficie_id)
    if db_type_superficie is None:
        raise HTTPException(status_code=404, detail="TypeSuperficie not found")
    return db_type_superficie


@router.post("/", response_model=TypeSuperficie)
def create_type_superficie(type_superficie: TypeSuperficieCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_superficie")
    return TypeSuperficieService.create_type_superficie(db=db, type_superficie=type_superficie)


@router.put("/{type_superficie_id}", response_model=TypeSuperficie)
def update_type_superficie(type_superficie_id: int, type_superficie: TypeSuperficieUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_superficie")
    db_type_superficie = TypeSuperficieService.update_type_superficie(db, type_superficie_id=type_superficie_id, type_superficie_update=type_superficie)
    if db_type_superficie is None:
        raise HTTPException(status_code=404, detail="TypeSuperficie not found")
    return db_type_superficie


@router.delete("/{type_superficie_id}")
def delete_type_superficie(type_superficie_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_superficie")
    success = TypeSuperficieService.delete_type_superficie(db, type_superficie_id=type_superficie_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeSuperficie not found")
    return {"message": "TypeSuperficie deleted successfully"}
