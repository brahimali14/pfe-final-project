import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.references.type_etablissement_proximite_service import TypeEtablissementProximiteService
from app.schemas.references.type_etablissement_proximite_schema import TypeEtablissementProximite, TypeEtablissementProximiteCreate, TypeEtablissementProximiteUpdate

router = APIRouter(prefix="/type_etablissements_proximite", tags=["type_etablissements_proximite"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=List[TypeEtablissementProximite])
def get_type_etablissements_proximite(db: Session = Depends(get_db)):
    logger.info(f"GET get_type_etablissements_proximite")
    return TypeEtablissementProximiteService.get_type_etablissements_proximite(db)

@router.get("/{type_etablissement_proximite_id}", response_model=TypeEtablissementProximite)
def get_type_etablissement_proximite(type_etablissement_proximite_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_etablissement_proximite")
    type_etablissement_proximite = TypeEtablissementProximiteService.get_type_etablissement_proximite_by_id(db, type_etablissement_proximite_id)
    if not type_etablissement_proximite:
        raise HTTPException(status_code=404, detail="Type etablissement proximite not found")
    return type_etablissement_proximite

@router.post("/", response_model=TypeEtablissementProximite)
def create_type_etablissement_proximite(type_etablissement_proximite: TypeEtablissementProximiteCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_etablissement_proximite")
    return TypeEtablissementProximiteService.create_type_etablissement_proximite(db, type_etablissement_proximite)

@router.put("/{type_etablissement_proximite_id}", response_model=TypeEtablissementProximite)
def update_type_etablissement_proximite(type_etablissement_proximite_id: int, type_etablissement_proximite_update: TypeEtablissementProximiteUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_etablissement_proximite")
    type_etablissement_proximite = TypeEtablissementProximiteService.update_type_etablissement_proximite(db, type_etablissement_proximite_id, type_etablissement_proximite_update)
    if not type_etablissement_proximite:
        raise HTTPException(status_code=404, detail="Type etablissement proximite not found")
    return type_etablissement_proximite

@router.delete("/{type_etablissement_proximite_id}")
def delete_type_etablissement_proximite(type_etablissement_proximite_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_etablissement_proximite")
    TypeEtablissementProximiteService.delete_type_etablissement_proximite(db, type_etablissement_proximite_id)
    return {"message": "Type etablissement proximite deleted"}