import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.core.rbac import is_privileged
from app.services.recensements.assurances_service import AssurancesService
from app.services.recensements.recensement_service import RecensementService
from app.schemas.recensements.assurances_schema import AssuranceAgricole, AssuranceAgricoleCreate, AssuranceAgricoleUpdate

router = APIRouter(prefix="/assurances-agricoles", tags=["assurances-agricoles"])
logger = logging.getLogger(__name__)



@router.get("/", response_model=List[AssuranceAgricole])
def get_assurances_agricoles(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_assurances_agricoles recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return AssurancesService.get_assurances_agricoles(db, recensement_id=recensement_id)

@router.get("/{recensement_id}/{type_assurance_id}", response_model=AssuranceAgricole)
def get_assurance_agricole(recensement_id: int, type_assurance_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_assurance_agricole")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    assurance_agricole = AssurancesService.get_assurance_agricole_by_id(db, recensement_id, type_assurance_id)
    if not assurance_agricole:
        raise HTTPException(status_code=404, detail="Assurance agricole not found")
    return assurance_agricole

@router.post("/", response_model=AssuranceAgricole)
def create_assurance_agricole(assurance_agricole: AssuranceAgricoleCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_assurance_agricole")
    RecensementService.assert_recensement_owner(db, assurance_agricole.recensement_id, current_user.id, is_privileged(db, current_user))
    return AssurancesService.create_assurance_agricole(db, assurance_agricole)

@router.put("/{recensement_id}/{type_assurance_id}", response_model=AssuranceAgricole)
def update_assurance_agricole(recensement_id: int, type_assurance_id: int, assurance_agricole_update: AssuranceAgricoleUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_assurance_agricole")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    assurance_agricole = AssurancesService.update_assurance_agricole(db, recensement_id, type_assurance_id, assurance_agricole_update)
    if not assurance_agricole:
        raise HTTPException(status_code=404, detail="Assurance agricole not found")
    return assurance_agricole

@router.delete("/{recensement_id}/{type_assurance_id}")
def delete_assurance_agricole(recensement_id: int, type_assurance_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_assurance_agricole")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    AssurancesService.delete_assurance_agricole(db, recensement_id, type_assurance_id)
    return {"message": "Assurance agricole deleted"}