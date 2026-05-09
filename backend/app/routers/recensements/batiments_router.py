import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.core.rbac import is_privileged
from app.services.recensements.batiments_service import BatimentsService
from app.services.recensements.recensement_service import RecensementService
from app.schemas.recensements.batiments_schema import Batiment, BatimentCreate, BatimentUpdate, Materiel, MaterielCreate, MaterielUpdate, MainOeuvre, MainOeuvreCreate, MainOeuvreUpdate, MenageAgricole, MenageAgricoleCreate, MenageAgricoleUpdate

router = APIRouter(prefix="", tags=["batiments"])
logger = logging.getLogger(__name__)


@router.get("/batiments/", response_model=List[Batiment])
def get_batiments(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_batiments recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return BatimentsService.get_batiments(db, recensement_id=recensement_id)

@router.get("/batiments/{recensement_id}/{type_batiment_id}", response_model=Batiment)
def get_batiment(recensement_id: int, type_batiment_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_batiment")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    batiment = BatimentsService.get_batiment_by_id(db, recensement_id, type_batiment_id)
    if not batiment:
        raise HTTPException(status_code=404, detail="Batiment not found")
    return batiment

@router.post("/batiments/", response_model=Batiment)
def create_batiment(batiment: BatimentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_batiment")
    RecensementService.assert_recensement_owner(db, batiment.recensement_id, current_user.id, is_privileged(db, current_user))
    return BatimentsService.create_batiment(db, batiment)

@router.put("/batiments/{recensement_id}/{type_batiment_id}", response_model=Batiment)
def update_batiment(recensement_id: int, type_batiment_id: int, batiment_update: BatimentUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_batiment")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    batiment = BatimentsService.update_batiment(db, recensement_id, type_batiment_id, batiment_update)
    if not batiment:
        raise HTTPException(status_code=404, detail="Batiment not found")
    return batiment

@router.delete("/batiments/{recensement_id}/{type_batiment_id}")
def delete_batiment(recensement_id: int, type_batiment_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_batiment")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    BatimentsService.delete_batiment(db, recensement_id, type_batiment_id)
    return {"message": "Batiment deleted"}

@router.get("/materiels/", response_model=List[Materiel])
def get_materiels(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_materiels recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return BatimentsService.get_materiels(db, recensement_id=recensement_id)

@router.get("/materiels/{recensement_id}/{type_materiel_id}", response_model=Materiel)
def get_materiel(recensement_id: int, type_materiel_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_materiel")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    materiel = BatimentsService.get_materiel_by_id(db, recensement_id, type_materiel_id)
    if not materiel:
        raise HTTPException(status_code=404, detail="Materiel not found")
    return materiel

@router.post("/materiels/", response_model=Materiel)
def create_materiel(materiel: MaterielCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_materiel")
    RecensementService.assert_recensement_owner(db, materiel.recensement_id, current_user.id, is_privileged(db, current_user))
    return BatimentsService.create_materiel(db, materiel)

@router.put("/materiels/{recensement_id}/{type_materiel_id}", response_model=Materiel)
def update_materiel(recensement_id: int, type_materiel_id: int, materiel_update: MaterielUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_materiel")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    materiel = BatimentsService.update_materiel(db, recensement_id, type_materiel_id, materiel_update)
    if not materiel:
        raise HTTPException(status_code=404, detail="Materiel not found")
    return materiel

@router.delete("/materiels/{recensement_id}/{type_materiel_id}")
def delete_materiel(recensement_id: int, type_materiel_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_materiel")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    BatimentsService.delete_materiel(db, recensement_id, type_materiel_id)
    return {"message": "Materiel deleted"}

@router.get("/main-oeuvre/", response_model=List[MainOeuvre])
def get_main_oeuvre(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_main_oeuvre recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return BatimentsService.get_main_oeuvre(db, recensement_id=recensement_id)

@router.get("/main-oeuvre/{recensement_id}/{type_travail_id}/{sexe_id}/{type_temps_id}", response_model=MainOeuvre)
def get_main_oeuvre_item(recensement_id: int, type_travail_id: int, sexe_id: int, type_temps_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_main_oeuvre_item")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    main_oeuvre = BatimentsService.get_main_oeuvre_by_id(db, recensement_id, type_travail_id, sexe_id, type_temps_id)
    if not main_oeuvre:
        raise HTTPException(status_code=404, detail="Main oeuvre not found")
    return main_oeuvre

@router.post("/main-oeuvre/", response_model=MainOeuvre)
def create_main_oeuvre(main_oeuvre: MainOeuvreCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_main_oeuvre")
    RecensementService.assert_recensement_owner(db, main_oeuvre.recensement_id, current_user.id, is_privileged(db, current_user))
    return BatimentsService.create_main_oeuvre(db, main_oeuvre)

@router.put("/main-oeuvre/{recensement_id}/{type_travail_id}/{sexe_id}/{type_temps_id}", response_model=MainOeuvre)
def update_main_oeuvre(recensement_id: int, type_travail_id: int, sexe_id: int, type_temps_id: int, main_oeuvre_update: MainOeuvreUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_main_oeuvre")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    main_oeuvre = BatimentsService.update_main_oeuvre(db, recensement_id, type_travail_id, sexe_id, type_temps_id, main_oeuvre_update)
    if not main_oeuvre:
        raise HTTPException(status_code=404, detail="Main oeuvre not found")
    return main_oeuvre

@router.delete("/main-oeuvre/{recensement_id}/{type_travail_id}/{sexe_id}/{type_temps_id}")
def delete_main_oeuvre(recensement_id: int, type_travail_id: int, sexe_id: int, type_temps_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_main_oeuvre")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    BatimentsService.delete_main_oeuvre(db, recensement_id, type_travail_id, sexe_id, type_temps_id)
    return {"message": "Main oeuvre deleted"}

@router.get("/menage-agricole/", response_model=List[MenageAgricole])
def get_menage_agricole(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_menage_agricole recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return BatimentsService.get_menage_agricole(db, recensement_id=recensement_id)

@router.get("/menage-agricole/{recensement_id}", response_model=MenageAgricole)
def get_menage_agricole_item(recensement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_menage_agricole_item")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    menage_agricole = BatimentsService.get_menage_agricole_by_id(db, recensement_id)
    if not menage_agricole:
        raise HTTPException(status_code=404, detail="Menage agricole not found")
    return menage_agricole

@router.post("/menage-agricole/", response_model=MenageAgricole)
def create_menage_agricole(menage_agricole: MenageAgricoleCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_menage_agricole")
    RecensementService.assert_recensement_owner(db, menage_agricole.recensement_id, current_user.id, is_privileged(db, current_user))
    return BatimentsService.create_menage_agricole(db, menage_agricole)

@router.put("/menage-agricole/{recensement_id}", response_model=MenageAgricole)
def update_menage_agricole(recensement_id: int, menage_agricole_update: MenageAgricoleUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_menage_agricole")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    menage_agricole = BatimentsService.update_menage_agricole(db, recensement_id, menage_agricole_update)
    if not menage_agricole:
        raise HTTPException(status_code=404, detail="Menage agricole not found")
    return menage_agricole

@router.delete("/menage-agricole/{recensement_id}")
def delete_menage_agricole(recensement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_menage_agricole")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    BatimentsService.delete_menage_agricole(db, recensement_id)
    return {"message": "Menage agricole deleted"}