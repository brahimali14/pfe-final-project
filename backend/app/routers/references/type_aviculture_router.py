import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_aviculture import TypeAviculture, TypeAvicultureCreate, TypeAvicultureUpdate
from app.services.references.type_aviculture_service import TypeAvicultureService

router = APIRouter(prefix="/type_avicultures", tags=["type_avicultures"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeAviculture])
def get_type_avicultures(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_avicultures")
    type_avicultures = TypeAvicultureService.get_type_avicultures(db, skip=skip, limit=limit)
    return type_avicultures


@router.get("/{type_aviculture_id}", response_model=TypeAviculture)
def get_type_aviculture(type_aviculture_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_aviculture")
    db_type_aviculture = TypeAvicultureService.get_type_aviculture(db, type_aviculture_id=type_aviculture_id)
    if db_type_aviculture is None:
        raise HTTPException(status_code=404, detail="TypeAviculture not found")
    return db_type_aviculture


@router.post("/", response_model=TypeAviculture)
def create_type_aviculture(type_aviculture: TypeAvicultureCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_aviculture")
    return TypeAvicultureService.create_type_aviculture(db=db, type_aviculture=type_aviculture)


@router.put("/{type_aviculture_id}", response_model=TypeAviculture)
def update_type_aviculture(type_aviculture_id: int, type_aviculture: TypeAvicultureUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_aviculture")
    db_type_aviculture = TypeAvicultureService.update_type_aviculture(db, type_aviculture_id=type_aviculture_id, type_aviculture_update=type_aviculture)
    if db_type_aviculture is None:
        raise HTTPException(status_code=404, detail="TypeAviculture not found")
    return db_type_aviculture


@router.delete("/{type_aviculture_id}")
def delete_type_aviculture(type_aviculture_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_aviculture")
    success = TypeAvicultureService.delete_type_aviculture(db, type_aviculture_id=type_aviculture_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeAviculture not found")
    return {"message": "TypeAviculture deleted successfully"}
