import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.references.type_organisation_agricole_service import TypeOrganisationAgricoleService
from app.schemas.references.type_organisation_agricole_schema import TypeOrganisationAgricole, TypeOrganisationAgricoleCreate, TypeOrganisationAgricoleUpdate

router = APIRouter(prefix="/type_organisations_agricoles", tags=["type_organisations_agricoles"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=List[TypeOrganisationAgricole])
def get_type_organisations_agricoles(db: Session = Depends(get_db)):
    logger.info(f"GET get_type_organisations_agricoles")
    return TypeOrganisationAgricoleService.get_type_organisations_agricoles(db)

@router.get("/{type_organisation_agricole_id}", response_model=TypeOrganisationAgricole)
def get_type_organisation_agricole(type_organisation_agricole_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_organisation_agricole")
    type_organisation_agricole = TypeOrganisationAgricoleService.get_type_organisation_agricole_by_id(db, type_organisation_agricole_id)
    if not type_organisation_agricole:
        raise HTTPException(status_code=404, detail="Type organisation agricole not found")
    return type_organisation_agricole

@router.post("/", response_model=TypeOrganisationAgricole)
def create_type_organisation_agricole(type_organisation_agricole: TypeOrganisationAgricoleCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_organisation_agricole")
    return TypeOrganisationAgricoleService.create_type_organisation_agricole(db, type_organisation_agricole)

@router.put("/{type_organisation_agricole_id}", response_model=TypeOrganisationAgricole)
def update_type_organisation_agricole(type_organisation_agricole_id: int, type_organisation_agricole_update: TypeOrganisationAgricoleUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_organisation_agricole")
    type_organisation_agricole = TypeOrganisationAgricoleService.update_type_organisation_agricole(db, type_organisation_agricole_id, type_organisation_agricole_update)
    if not type_organisation_agricole:
        raise HTTPException(status_code=404, detail="Type organisation agricole not found")
    return type_organisation_agricole

@router.delete("/{type_organisation_agricole_id}")
def delete_type_organisation_agricole(type_organisation_agricole_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_organisation_agricole")
    TypeOrganisationAgricoleService.delete_type_organisation_agricole(db, type_organisation_agricole_id)
    return {"message": "Type organisation agricole deleted"}