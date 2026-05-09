import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_assurance import TypeAssurance, TypeAssuranceCreate, TypeAssuranceUpdate
from app.services.references.type_assurance_service import TypeAssuranceService

router = APIRouter(prefix="/type_assurances", tags=["type_assurances"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeAssurance])
def get_type_assurances(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_assurances")
    type_assurances = TypeAssuranceService.get_type_assurances(db, skip=skip, limit=limit)
    return type_assurances


@router.get("/{type_assurance_id}", response_model=TypeAssurance)
def get_type_assurance(type_assurance_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_assurance")
    db_type_assurance = TypeAssuranceService.get_type_assurance(db, type_assurance_id=type_assurance_id)
    if db_type_assurance is None:
        raise HTTPException(status_code=404, detail="TypeAssurance not found")
    return db_type_assurance


@router.post("/", response_model=TypeAssurance)
def create_type_assurance(type_assurance: TypeAssuranceCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_assurance")
    return TypeAssuranceService.create_type_assurance(db=db, type_assurance=type_assurance)


@router.put("/{type_assurance_id}", response_model=TypeAssurance)
def update_type_assurance(type_assurance_id: int, type_assurance: TypeAssuranceUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_assurance")
    db_type_assurance = TypeAssuranceService.update_type_assurance(db, type_assurance_id=type_assurance_id, type_assurance_update=type_assurance)
    if db_type_assurance is None:
        raise HTTPException(status_code=404, detail="TypeAssurance not found")
    return db_type_assurance


@router.delete("/{type_assurance_id}")
def delete_type_assurance(type_assurance_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_assurance")
    success = TypeAssuranceService.delete_type_assurance(db, type_assurance_id=type_assurance_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeAssurance not found")
    return {"message": "TypeAssurance deleted successfully"}
