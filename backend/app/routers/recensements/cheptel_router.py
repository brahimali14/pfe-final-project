import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.core.rbac import is_privileged
from app.services.recensements.cheptel_service import CheptelService
from app.services.recensements.recensement_service import RecensementService
from app.schemas.recensements.cheptel_schema import Cheptel, CheptelCreate, CheptelUpdate, Bovin, BovinCreate, BovinUpdate, Aviculture, AvicultureCreate, AvicultureUpdate, Apiculture, ApicultureCreate, ApicultureUpdate

router = APIRouter(prefix="/cheptel", tags=["cheptel"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[Cheptel])
def get_cheptel(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_cheptel recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return CheptelService.get_cheptel(db, recensement_id=recensement_id)

@router.get("/{recensement_id}/{animal_type_id}", response_model=Cheptel)
def get_cheptel_item(recensement_id: int, animal_type_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_cheptel_item")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    cheptel = CheptelService.get_cheptel_by_id(db, recensement_id, animal_type_id)
    if not cheptel:
        raise HTTPException(status_code=404, detail="Cheptel not found")
    return cheptel

@router.post("/", response_model=Cheptel)
def create_cheptel(cheptel: CheptelCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_cheptel")
    RecensementService.assert_recensement_owner(db, cheptel.recensement_id, current_user.id, is_privileged(db, current_user))
    return CheptelService.create_cheptel(db, cheptel)

@router.put("/{recensement_id}/{animal_type_id}", response_model=Cheptel)
def update_cheptel(recensement_id: int, animal_type_id: int, cheptel_update: CheptelUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_cheptel")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    cheptel = CheptelService.update_cheptel(db, recensement_id, animal_type_id, cheptel_update)
    if not cheptel:
        raise HTTPException(status_code=404, detail="Cheptel not found")
    return cheptel

@router.delete("/{recensement_id}/{animal_type_id}")
def delete_cheptel(recensement_id: int, animal_type_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_cheptel")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    CheptelService.delete_cheptel(db, recensement_id, animal_type_id)
    return {"message": "Cheptel deleted"}

@router.get("/bovins/", response_model=List[Bovin])
def get_bovins(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_bovins recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return CheptelService.get_bovins(db, recensement_id=recensement_id)

@router.get("/bovins/{recensement_id}/{categorie_bovin_id}", response_model=Bovin)
def get_bovin(recensement_id: int, categorie_bovin_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_bovin")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    bovin = CheptelService.get_bovin_by_id(db, recensement_id, categorie_bovin_id)
    if not bovin:
        raise HTTPException(status_code=404, detail="Bovin not found")
    return bovin

@router.post("/bovins/", response_model=Bovin)
def create_bovin(bovin: BovinCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_bovin")
    RecensementService.assert_recensement_owner(db, bovin.recensement_id, current_user.id, is_privileged(db, current_user))
    return CheptelService.create_bovin(db, bovin)

@router.put("/bovins/{recensement_id}/{categorie_bovin_id}", response_model=Bovin)
def update_bovin(recensement_id: int, categorie_bovin_id: int, bovin_update: BovinUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_bovin")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    bovin = CheptelService.update_bovin(db, recensement_id, categorie_bovin_id, bovin_update)
    if not bovin:
        raise HTTPException(status_code=404, detail="Bovin not found")
    return bovin

@router.delete("/bovins/{recensement_id}/{categorie_bovin_id}")
def delete_bovin(recensement_id: int, categorie_bovin_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_bovin")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    CheptelService.delete_bovin(db, recensement_id, categorie_bovin_id)
    return {"message": "Bovin deleted"}

@router.get("/aviculture/", response_model=List[Aviculture])
def get_aviculture(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_aviculture recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return CheptelService.get_aviculture(db, recensement_id=recensement_id)

@router.get("/aviculture/{recensement_id}/{type_aviculture_id}", response_model=Aviculture)
def get_aviculture_item(recensement_id: int, type_aviculture_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_aviculture_item")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    aviculture = CheptelService.get_aviculture_by_id(db, recensement_id, type_aviculture_id)
    if not aviculture:
        raise HTTPException(status_code=404, detail="Aviculture not found")
    return aviculture

@router.post("/aviculture/", response_model=Aviculture)
def create_aviculture(aviculture: AvicultureCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_aviculture")
    RecensementService.assert_recensement_owner(db, aviculture.recensement_id, current_user.id, is_privileged(db, current_user))
    return CheptelService.create_aviculture(db, aviculture)

@router.put("/aviculture/{recensement_id}/{type_aviculture_id}", response_model=Aviculture)
def update_aviculture(recensement_id: int, type_aviculture_id: int, aviculture_update: AvicultureUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_aviculture")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    aviculture = CheptelService.update_aviculture(db, recensement_id, type_aviculture_id, aviculture_update)
    if not aviculture:
        raise HTTPException(status_code=404, detail="Aviculture not found")
    return aviculture

@router.delete("/aviculture/{recensement_id}/{type_aviculture_id}")
def delete_aviculture(recensement_id: int, type_aviculture_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_aviculture")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    CheptelService.delete_aviculture(db, recensement_id, type_aviculture_id)
    return {"message": "Aviculture deleted"}

@router.get("/apiculture/", response_model=List[Apiculture])
def get_apiculture(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_apiculture recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return CheptelService.get_apiculture(db, recensement_id=recensement_id)

@router.get("/apiculture/{recensement_id}/{type_ruche_id}", response_model=Apiculture)
def get_apiculture_item(recensement_id: int, type_ruche_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_apiculture_item")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    apiculture = CheptelService.get_apiculture_by_id(db, recensement_id, type_ruche_id)
    if not apiculture:
        raise HTTPException(status_code=404, detail="Apiculture not found")
    return apiculture

@router.post("/apiculture/", response_model=Apiculture)
def create_apiculture(apiculture: ApicultureCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_apiculture")
    RecensementService.assert_recensement_owner(db, apiculture.recensement_id, current_user.id, is_privileged(db, current_user))
    return CheptelService.create_apiculture(db, apiculture)

@router.put("/apiculture/{recensement_id}/{type_ruche_id}", response_model=Apiculture)
def update_apiculture(recensement_id: int, type_ruche_id: int, apiculture_update: ApicultureUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_apiculture")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    apiculture = CheptelService.update_apiculture(db, recensement_id, type_ruche_id, apiculture_update)
    if not apiculture:
        raise HTTPException(status_code=404, detail="Apiculture not found")
    return apiculture

@router.delete("/apiculture/{recensement_id}/{type_ruche_id}")
def delete_apiculture(recensement_id: int, type_ruche_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_apiculture")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    CheptelService.delete_apiculture(db, recensement_id, type_ruche_id)
    return {"message": "Apiculture deleted"}