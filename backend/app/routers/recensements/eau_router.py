import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.core.rbac import is_privileged
from app.services.recensements.eau_service import EauService
from app.services.recensements.recensement_service import RecensementService
from app.schemas.recensements.eau_schema import OuvrageEau, OuvrageEauCreate, OuvrageEauUpdate, Irrigation, IrrigationCreate, IrrigationUpdate, Intrant, IntrantCreate, IntrantUpdate

router = APIRouter(prefix="/eau", tags=["eau"])
logger = logging.getLogger(__name__)


@router.get("/ouvrages-eau/", response_model=List[OuvrageEau])
def get_ouvrages_eau(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_ouvrages_eau recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return EauService.get_ouvrages_eau(db, recensement_id=recensement_id)

@router.get("/ouvrages-eau/{recensement_id}/{type_ouvrage_id}", response_model=OuvrageEau)
def get_ouvrage_eau(recensement_id: int, type_ouvrage_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_ouvrage_eau")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    ouvrage_eau = EauService.get_ouvrage_eau_by_id(db, recensement_id, type_ouvrage_id)
    if not ouvrage_eau:
        raise HTTPException(status_code=404, detail="Ouvrage eau not found")
    return ouvrage_eau

@router.post("/ouvrages-eau/", response_model=OuvrageEau)
def create_ouvrage_eau(ouvrage_eau: OuvrageEauCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_ouvrage_eau")
    RecensementService.assert_recensement_owner(db, ouvrage_eau.recensement_id, current_user.id, is_privileged(db, current_user))
    return EauService.create_ouvrage_eau(db, ouvrage_eau)

@router.put("/ouvrages-eau/{recensement_id}/{type_ouvrage_id}", response_model=OuvrageEau)
def update_ouvrage_eau(recensement_id: int, type_ouvrage_id: int, ouvrage_eau_update: OuvrageEauUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_ouvrage_eau")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    ouvrage_eau = EauService.update_ouvrage_eau(db, recensement_id, type_ouvrage_id, ouvrage_eau_update)
    if not ouvrage_eau:
        raise HTTPException(status_code=404, detail="Ouvrage eau not found")
    return ouvrage_eau

@router.delete("/ouvrages-eau/{recensement_id}/{type_ouvrage_id}")
def delete_ouvrage_eau(recensement_id: int, type_ouvrage_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_ouvrage_eau")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    EauService.delete_ouvrage_eau(db, recensement_id, type_ouvrage_id)
    return {"message": "Ouvrage eau deleted"}

@router.get("/irrigation/", response_model=List[Irrigation])
def get_irrigation(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_irrigation recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return EauService.get_irrigation(db, recensement_id=recensement_id)

@router.get("/irrigation/{recensement_id}/{mode_irrigation_id}", response_model=Irrigation)
def get_irrigation_item(recensement_id: int, mode_irrigation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_irrigation_item")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    irrigation = EauService.get_irrigation_by_id(db, recensement_id, mode_irrigation_id)
    if not irrigation:
        raise HTTPException(status_code=404, detail="Irrigation not found")
    return irrigation

@router.post("/irrigation/", response_model=Irrigation)
def create_irrigation(irrigation: IrrigationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_irrigation")
    RecensementService.assert_recensement_owner(db, irrigation.recensement_id, current_user.id, is_privileged(db, current_user))
    return EauService.create_irrigation(db, irrigation)

@router.put("/irrigation/{recensement_id}/{mode_irrigation_id}", response_model=Irrigation)
def update_irrigation(recensement_id: int, mode_irrigation_id: int, irrigation_update: IrrigationUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_irrigation")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    irrigation = EauService.update_irrigation(db, recensement_id, mode_irrigation_id, irrigation_update)
    if not irrigation:
        raise HTTPException(status_code=404, detail="Irrigation not found")
    return irrigation

@router.delete("/irrigation/{recensement_id}/{mode_irrigation_id}")
def delete_irrigation(recensement_id: int, mode_irrigation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_irrigation")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    EauService.delete_irrigation(db, recensement_id, mode_irrigation_id)
    return {"message": "Irrigation deleted"}

@router.get("/intrants/", response_model=List[Intrant])
def get_intrants(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_intrants recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return EauService.get_intrants(db, recensement_id=recensement_id)

@router.get("/intrants/{recensement_id}", response_model=Intrant)
def get_intrant(recensement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_intrant")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    intrant = EauService.get_intrant_by_id(db, recensement_id)
    if not intrant:
        raise HTTPException(status_code=404, detail="Intrant not found")
    return intrant

@router.post("/intrants/", response_model=Intrant)
def create_intrant(intrant: IntrantCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_intrant")
    RecensementService.assert_recensement_owner(db, intrant.recensement_id, current_user.id, is_privileged(db, current_user))
    return EauService.create_intrant(db, intrant)

@router.put("/intrants/{recensement_id}", response_model=Intrant)
def update_intrant(recensement_id: int, intrant_update: IntrantUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_intrant")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    intrant = EauService.update_intrant(db, recensement_id, intrant_update)
    if not intrant:
        raise HTTPException(status_code=404, detail="Intrant not found")
    return intrant

@router.delete("/intrants/{recensement_id}")
def delete_intrant(recensement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_intrant")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    EauService.delete_intrant(db, recensement_id)
    return {"message": "Intrant deleted"}