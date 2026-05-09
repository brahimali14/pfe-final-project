import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.categorie_culture import CategorieCulture, CategorieCultureCreate, CategorieCultureUpdate
from app.services.references.categorie_culture_service import CategorieCultureService

router = APIRouter(prefix="/categorie_cultures", tags=["categorie_cultures"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[CategorieCulture])
def get_categorie_cultures(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_categorie_cultures")
    categorie_cultures = CategorieCultureService.get_categorie_cultures(db, skip=skip, limit=limit)
    return categorie_cultures


@router.get("/{categorie_culture_id}", response_model=CategorieCulture)
def get_categorie_culture(categorie_culture_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_categorie_culture")
    db_categorie_culture = CategorieCultureService.get_categorie_culture(db, categorie_culture_id=categorie_culture_id)
    if db_categorie_culture is None:
        raise HTTPException(status_code=404, detail="CategorieCulture not found")
    return db_categorie_culture


@router.post("/", response_model=CategorieCulture)
def create_categorie_culture(categorie_culture: CategorieCultureCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_categorie_culture")
    return CategorieCultureService.create_categorie_culture(db=db, categorie_culture=categorie_culture)


@router.put("/{categorie_culture_id}", response_model=CategorieCulture)
def update_categorie_culture(categorie_culture_id: int, categorie_culture: CategorieCultureUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_categorie_culture")
    db_categorie_culture = CategorieCultureService.update_categorie_culture(db, categorie_culture_id=categorie_culture_id, categorie_culture_update=categorie_culture)
    if db_categorie_culture is None:
        raise HTTPException(status_code=404, detail="CategorieCulture not found")
    return db_categorie_culture


@router.delete("/{categorie_culture_id}")
def delete_categorie_culture(categorie_culture_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_categorie_culture")
    success = CategorieCultureService.delete_categorie_culture(db, categorie_culture_id=categorie_culture_id)
    if not success:
        raise HTTPException(status_code=404, detail="CategorieCulture not found")
    return {"message": "CategorieCulture deleted successfully"}
