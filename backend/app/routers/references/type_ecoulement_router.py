import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.references.type_ecoulement_service import TypeEcoulementService
from app.schemas.references.type_ecoulement_schema import TypeEcoulement, TypeEcoulementCreate, TypeEcoulementUpdate

router = APIRouter(prefix="/type_ecoulements", tags=["type_ecoulements"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=List[TypeEcoulement])
def get_type_ecoulements(db: Session = Depends(get_db)):
    logger.info(f"GET get_type_ecoulements")
    return TypeEcoulementService.get_type_ecoulements(db)

@router.get("/{type_ecoulement_id}", response_model=TypeEcoulement)
def get_type_ecoulement(type_ecoulement_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_ecoulement")
    type_ecoulement = TypeEcoulementService.get_type_ecoulement_by_id(db, type_ecoulement_id)
    if not type_ecoulement:
        raise HTTPException(status_code=404, detail="Type ecoulement not found")
    return type_ecoulement

@router.post("/", response_model=TypeEcoulement)
def create_type_ecoulement(type_ecoulement: TypeEcoulementCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_ecoulement")
    return TypeEcoulementService.create_type_ecoulement(db, type_ecoulement)

@router.put("/{type_ecoulement_id}", response_model=TypeEcoulement)
def update_type_ecoulement(type_ecoulement_id: int, type_ecoulement_update: TypeEcoulementUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_ecoulement")
    type_ecoulement = TypeEcoulementService.update_type_ecoulement(db, type_ecoulement_id, type_ecoulement_update)
    if not type_ecoulement:
        raise HTTPException(status_code=404, detail="Type ecoulement not found")
    return type_ecoulement

@router.delete("/{type_ecoulement_id}")
def delete_type_ecoulement(type_ecoulement_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_ecoulement")
    TypeEcoulementService.delete_type_ecoulement(db, type_ecoulement_id)
    return {"message": "Type ecoulement deleted"}