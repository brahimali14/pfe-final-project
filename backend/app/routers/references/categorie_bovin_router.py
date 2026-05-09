import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.categorie_bovin import CategorieBovin, CategorieBovinCreate, CategorieBovinUpdate
from app.services.references.categorie_bovin_service import CategorieBovinService

router = APIRouter(prefix="/categorie_bovins", tags=["categorie_bovins"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[CategorieBovin])
def get_categorie_bovins(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_categorie_bovins")
    categorie_bovins = CategorieBovinService.get_categorie_bovins(db, skip=skip, limit=limit)
    return categorie_bovins


@router.get("/{categorie_bovin_id}", response_model=CategorieBovin)
def get_categorie_bovin(categorie_bovin_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_categorie_bovin")
    db_categorie_bovin = CategorieBovinService.get_categorie_bovin(db, categorie_bovin_id=categorie_bovin_id)
    if db_categorie_bovin is None:
        raise HTTPException(status_code=404, detail="CategorieBovin not found")
    return db_categorie_bovin


@router.post("/", response_model=CategorieBovin)
def create_categorie_bovin(categorie_bovin: CategorieBovinCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_categorie_bovin")
    return CategorieBovinService.create_categorie_bovin(db=db, categorie_bovin=categorie_bovin)


@router.put("/{categorie_bovin_id}", response_model=CategorieBovin)
def update_categorie_bovin(categorie_bovin_id: int, categorie_bovin: CategorieBovinUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_categorie_bovin")
    db_categorie_bovin = CategorieBovinService.update_categorie_bovin(db, categorie_bovin_id=categorie_bovin_id, categorie_bovin_update=categorie_bovin)
    if db_categorie_bovin is None:
        raise HTTPException(status_code=404, detail="CategorieBovin not found")
    return db_categorie_bovin


@router.delete("/{categorie_bovin_id}")
def delete_categorie_bovin(categorie_bovin_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_categorie_bovin")
    success = CategorieBovinService.delete_categorie_bovin(db, categorie_bovin_id=categorie_bovin_id)
    if not success:
        raise HTTPException(status_code=404, detail="CategorieBovin not found")
    return {"message": "CategorieBovin deleted successfully"}
