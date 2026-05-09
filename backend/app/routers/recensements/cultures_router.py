import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.core.rbac import is_privileged
from app.services.recensements.cultures_service import CulturesService
from app.services.recensements.recensement_service import RecensementService
from app.schemas.recensements.cultures_schema import Culture, CultureCreate, CultureUpdate, Arbre, ArbreCreate, ArbreUpdate

router = APIRouter(prefix="", tags=["cultures"])
logger = logging.getLogger(__name__)



@router.get("/cultures/", response_model=List[Culture])
def get_cultures(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_cultures recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return CulturesService.get_cultures(db, recensement_id=recensement_id)

@router.get("/cultures/{recensement_id}/{type_culture_id}", response_model=Culture)
def get_culture(recensement_id: int, type_culture_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_culture")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    culture = CulturesService.get_culture_by_id(db, recensement_id, type_culture_id)
    if not culture:
        raise HTTPException(status_code=404, detail="Culture not found")
    return culture

@router.post("/cultures/", response_model=Culture)
def create_culture(culture: CultureCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_culture")
    RecensementService.assert_recensement_owner(db, culture.recensement_id, current_user.id, is_privileged(db, current_user))
    return CulturesService.create_culture(db, culture)

@router.put("/cultures/{recensement_id}/{type_culture_id}", response_model=Culture)
def update_culture(recensement_id: int, type_culture_id: int, culture_update: CultureUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_culture")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    culture = CulturesService.update_culture(db, recensement_id, type_culture_id, culture_update)
    if not culture:
        raise HTTPException(status_code=404, detail="Culture not found")
    return culture

@router.delete("/cultures/{recensement_id}/{type_culture_id}")
def delete_culture(recensement_id: int, type_culture_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_culture")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    CulturesService.delete_culture(db, recensement_id, type_culture_id)
    return {"message": "Culture deleted"}

@router.get("/arbres/", response_model=List[Arbre])
def get_arbres(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_arbres recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return CulturesService.get_arbres(db, recensement_id=recensement_id)

@router.get("/arbres/{recensement_id}/{type_arbre_id}", response_model=Arbre)
def get_arbre(recensement_id: int, type_arbre_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_arbre")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    arbre = CulturesService.get_arbre_by_id(db, recensement_id, type_arbre_id)
    if not arbre:
        raise HTTPException(status_code=404, detail="Arbre not found")
    return arbre

@router.post("/arbres/", response_model=Arbre)
def create_arbre(arbre: ArbreCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_arbre")
    RecensementService.assert_recensement_owner(db, arbre.recensement_id, current_user.id, is_privileged(db, current_user))
    return CulturesService.create_arbre(db, arbre)

@router.put("/arbres/{recensement_id}/{type_arbre_id}", response_model=Arbre)
def update_arbre(recensement_id: int, type_arbre_id: int, arbre_update: ArbreUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_arbre")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    arbre = CulturesService.update_arbre(db, recensement_id, type_arbre_id, arbre_update)
    if not arbre:
        raise HTTPException(status_code=404, detail="Arbre not found")
    return arbre

@router.delete("/arbres/{recensement_id}/{type_arbre_id}")
def delete_arbre(recensement_id: int, type_arbre_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_arbre")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    CulturesService.delete_arbre(db, recensement_id, type_arbre_id)
    return {"message": "Arbre deleted"}