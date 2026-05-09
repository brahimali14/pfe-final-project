import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.references.type_marche_service import TypeMarcheService
from app.schemas.references.type_marche_schema import TypeMarche, TypeMarcheCreate, TypeMarcheUpdate

router = APIRouter(prefix="/type_marches", tags=["type_marches"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=List[TypeMarche])
def get_type_marches(db: Session = Depends(get_db)):
    logger.info(f"GET get_type_marches")
    return TypeMarcheService.get_type_marches(db)

@router.get("/{type_marche_id}", response_model=TypeMarche)
def get_type_marche(type_marche_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_marche")
    type_marche = TypeMarcheService.get_type_marche_by_id(db, type_marche_id)
    if not type_marche:
        raise HTTPException(status_code=404, detail="Type marche not found")
    return type_marche

@router.post("/", response_model=TypeMarche)
def create_type_marche(type_marche: TypeMarcheCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_marche")
    return TypeMarcheService.create_type_marche(db, type_marche)

@router.put("/{type_marche_id}", response_model=TypeMarche)
def update_type_marche(type_marche_id: int, type_marche_update: TypeMarcheUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_marche")
    type_marche = TypeMarcheService.update_type_marche(db, type_marche_id, type_marche_update)
    if not type_marche:
        raise HTTPException(status_code=404, detail="Type marche not found")
    return type_marche

@router.delete("/{type_marche_id}")
def delete_type_marche(type_marche_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_marche")
    TypeMarcheService.delete_type_marche(db, type_marche_id)
    return {"message": "Type marche deleted"}