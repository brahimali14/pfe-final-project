import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_culture import TypeCulture, TypeCultureCreate, TypeCultureUpdate
from app.services.references.type_culture_service import TypeCultureService

router = APIRouter(prefix="/type_cultures", tags=["type_cultures"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeCulture])
def get_type_cultures(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_cultures")
    type_cultures = TypeCultureService.get_type_cultures(db, skip=skip, limit=limit)
    return type_cultures


@router.get("/{type_culture_id}", response_model=TypeCulture)
def get_type_culture(type_culture_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_culture")
    db_type_culture = TypeCultureService.get_type_culture(db, type_culture_id=type_culture_id)
    if db_type_culture is None:
        raise HTTPException(status_code=404, detail="TypeCulture not found")
    return db_type_culture


@router.post("/", response_model=TypeCulture)
def create_type_culture(type_culture: TypeCultureCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_culture")
    return TypeCultureService.create_type_culture(db=db, type_culture=type_culture)


@router.put("/{type_culture_id}", response_model=TypeCulture)
def update_type_culture(type_culture_id: int, type_culture: TypeCultureUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_culture")
    db_type_culture = TypeCultureService.update_type_culture(db, type_culture_id=type_culture_id, type_culture_update=type_culture)
    if db_type_culture is None:
        raise HTTPException(status_code=404, detail="TypeCulture not found")
    return db_type_culture


@router.delete("/{type_culture_id}")
def delete_type_culture(type_culture_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_culture")
    success = TypeCultureService.delete_type_culture(db, type_culture_id=type_culture_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeCulture not found")
    return {"message": "TypeCulture deleted successfully"}
