import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.categorie_batiment import CategorieBatiment, CategorieBatimentCreate, CategorieBatimentUpdate
from app.services.references.categorie_batiment_service import CategorieBatimentService

router = APIRouter(prefix="/categorie_batiments", tags=["CategorieBatiments"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[CategorieBatiment])
def get_categorie_batiments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_categorie_batiments")
    categorie_batiments = CategorieBatimentService.get_categorie_batiments(db, skip=skip, limit=limit)
    return categorie_batiments


@router.get("/{categorie_batiment_id}", response_model=CategorieBatiment)
def get_categorie_batiment(categorie_batiment_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_categorie_batiment")
    db_categorie_batiment = CategorieBatimentService.get_categorie_batiment(db, categorie_batiment_id=categorie_batiment_id)
    if db_categorie_batiment is None:
        raise HTTPException(status_code=404, detail="CategorieBatiment not found")
    return db_categorie_batiment


@router.post("/", response_model=CategorieBatiment)
def create_categorie_batiment(categorie_batiment: CategorieBatimentCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_categorie_batiment")
    return CategorieBatimentService.create_categorie_batiment(db=db, categorie_batiment=categorie_batiment)


@router.put("/{categorie_batiment_id}", response_model=CategorieBatiment)
def update_categorie_batiment(categorie_batiment_id: int, categorie_batiment: CategorieBatimentUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_categorie_batiment")
    db_categorie_batiment = CategorieBatimentService.update_categorie_batiment(db, categorie_batiment_id=categorie_batiment_id, categorie_batiment_update=categorie_batiment)
    if db_categorie_batiment is None:
        raise HTTPException(status_code=404, detail="CategorieBatiment not found")
    return db_categorie_batiment


@router.delete("/{categorie_batiment_id}")
def delete_categorie_batiment(categorie_batiment_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_categorie_batiment")
    success = CategorieBatimentService.delete_categorie_batiment(db, categorie_batiment_id=categorie_batiment_id)
    if not success:
        raise HTTPException(status_code=404, detail="CategorieBatiment not found")
    return {"message": "CategorieBatiment deleted successfully"}
