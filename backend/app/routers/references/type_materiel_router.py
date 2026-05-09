import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_materiel import TypeMateriel, TypeMaterielCreate, TypeMaterielUpdate
from app.services.references.type_materiel_service import TypeMaterielService

router = APIRouter(prefix="/type_materiels", tags=["type_materiels"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeMateriel])
def get_type_materiels(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_materiels")
    type_materiels = TypeMaterielService.get_type_materiels(db, skip=skip, limit=limit)
    return type_materiels


@router.get("/{type_materiel_id}", response_model=TypeMateriel)
def get_type_materiel(type_materiel_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_materiel")
    db_type_materiel = TypeMaterielService.get_type_materiel(db, type_materiel_id=type_materiel_id)
    if db_type_materiel is None:
        raise HTTPException(status_code=404, detail="TypeMateriel not found")
    return db_type_materiel


@router.post("/", response_model=TypeMateriel)
def create_type_materiel(type_materiel: TypeMaterielCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_materiel")
    return TypeMaterielService.create_type_materiel(db=db, type_materiel=type_materiel)


@router.put("/{type_materiel_id}", response_model=TypeMateriel)
def update_type_materiel(type_materiel_id: int, type_materiel: TypeMaterielUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_materiel")
    db_type_materiel = TypeMaterielService.update_type_materiel(db, type_materiel_id=type_materiel_id, type_materiel_update=type_materiel)
    if db_type_materiel is None:
        raise HTTPException(status_code=404, detail="TypeMateriel not found")
    return db_type_materiel


@router.delete("/{type_materiel_id}")
def delete_type_materiel(type_materiel_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_materiel")
    success = TypeMaterielService.delete_type_materiel(db, type_materiel_id=type_materiel_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeMateriel not found")
    return {"message": "TypeMateriel deleted successfully"}
