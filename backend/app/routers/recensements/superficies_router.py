import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.core.rbac import is_privileged
from app.services.recensements.superficie_service import SuperficieService
from app.services.recensements.recensement_service import RecensementService
from app.schemas.recensements.superficie_schema import Superficie, SuperficieCreate, SuperficieUpdate

router = APIRouter(prefix="/superficies", tags=["superficies"])
logger = logging.getLogger(__name__)



@router.get("/", response_model=List[Superficie])
def get_superficies(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_superficies recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return SuperficieService.get_superficies(db, recensement_id=recensement_id)

@router.get("/{recensement_id}/{type_superficie_id}", response_model=Superficie)
def get_superficie(recensement_id: int, type_superficie_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_superficie")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    superficie = SuperficieService.get_superficie_by_id(db, recensement_id, type_superficie_id)
    if not superficie:
        raise HTTPException(status_code=404, detail="Superficie not found")
    return superficie

@router.post("/", response_model=Superficie)
def create_superficie(superficie: SuperficieCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_superficie")
    RecensementService.assert_recensement_owner(db, superficie.recensement_id, current_user.id, is_privileged(db, current_user))
    return SuperficieService.create_superficie(db, superficie)

@router.put("/{recensement_id}/{type_superficie_id}", response_model=Superficie)
def update_superficie(recensement_id: int, type_superficie_id: int, superficie_update: SuperficieUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_superficie")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    superficie = SuperficieService.update_superficie(db, recensement_id, type_superficie_id, superficie_update)
    if not superficie:
        raise HTTPException(status_code=404, detail="Superficie not found")
    return superficie

@router.delete("/{recensement_id}/{type_superficie_id}")
def delete_superficie(recensement_id: int, type_superficie_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_superficie")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    SuperficieService.delete_superficie(db, recensement_id, type_superficie_id)
    return {"message": "Superficie deleted"}