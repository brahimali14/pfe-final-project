import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.references.type_assurance_agricole_service import TypeAssuranceAgricoleService
from app.schemas.references.type_assurance_agricole_schema import TypeAssuranceAgricole, TypeAssuranceAgricoleCreate, TypeAssuranceAgricoleUpdate

router = APIRouter(prefix="/type_assurances_agricoles", tags=["type_assurances_agricoles"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=List[TypeAssuranceAgricole])
def get_type_assurances_agricoles(db: Session = Depends(get_db)):
    logger.info(f"GET get_type_assurances_agricoles")
    return TypeAssuranceAgricoleService.get_type_assurances_agricoles(db)

@router.get("/{type_assurance_agricole_id}", response_model=TypeAssuranceAgricole)
def get_type_assurance_agricole(type_assurance_agricole_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_assurance_agricole")
    type_assurance_agricole = TypeAssuranceAgricoleService.get_type_assurance_agricole_by_id(db, type_assurance_agricole_id)
    if not type_assurance_agricole:
        raise HTTPException(status_code=404, detail="Type assurance agricole not found")
    return type_assurance_agricole

@router.post("/", response_model=TypeAssuranceAgricole)
def create_type_assurance_agricole(type_assurance_agricole: TypeAssuranceAgricoleCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_assurance_agricole")
    return TypeAssuranceAgricoleService.create_type_assurance_agricole(db, type_assurance_agricole)

@router.put("/{type_assurance_agricole_id}", response_model=TypeAssuranceAgricole)
def update_type_assurance_agricole(type_assurance_agricole_id: int, type_assurance_agricole_update: TypeAssuranceAgricoleUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_assurance_agricole")
    type_assurance_agricole = TypeAssuranceAgricoleService.update_type_assurance_agricole(db, type_assurance_agricole_id, type_assurance_agricole_update)
    if not type_assurance_agricole:
        raise HTTPException(status_code=404, detail="Type assurance agricole not found")
    return type_assurance_agricole

@router.delete("/{type_assurance_agricole_id}")
def delete_type_assurance_agricole(type_assurance_agricole_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_assurance_agricole")
    TypeAssuranceAgricoleService.delete_type_assurance_agricole(db, type_assurance_agricole_id)
    return {"message": "Type assurance agricole deleted"}