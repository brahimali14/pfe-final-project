import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.core.rbac import is_privileged
from app.services.recensements.environnement_service import EnvironnementService
from app.services.recensements.recensement_service import RecensementService
from app.schemas.recensements.environnement_schema import EtablissementProximite, EtablissementProximiteCreate, EtablissementProximiteUpdate, EcoulementProduit, EcoulementProduitCreate, EcoulementProduitUpdate, MarcheProduit, MarcheProduitCreate, MarcheProduitUpdate, OrganisationAgricole, OrganisationAgricoleCreate, OrganisationAgricoleUpdate

router = APIRouter(prefix="/environnements", tags=["environnements"])
logger = logging.getLogger(__name__)


@router.get("/etablissements-proximite/", response_model=List[EtablissementProximite])
def get_etablissements_proximite(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_etablissements_proximite recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return EnvironnementService.get_etablissements_proximite(db, recensement_id=recensement_id)

@router.get("/etablissements-proximite/{recensement_id}/{type_etablissement_id}", response_model=EtablissementProximite)
def get_etablissement_proximite(recensement_id: int, type_etablissement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_etablissement_proximite")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    etablissement_proximite = EnvironnementService.get_etablissement_proximite_by_id(db, recensement_id, type_etablissement_id)
    if not etablissement_proximite:
        raise HTTPException(status_code=404, detail="Etablissement proximite not found")
    return etablissement_proximite

@router.post("/etablissements-proximite/", response_model=EtablissementProximite)
def create_etablissement_proximite(etablissement_proximite: EtablissementProximiteCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_etablissement_proximite")
    RecensementService.assert_recensement_owner(db, etablissement_proximite.recensement_id, current_user.id, is_privileged(db, current_user))
    return EnvironnementService.create_etablissement_proximite(db, etablissement_proximite)

@router.put("/etablissements-proximite/{recensement_id}/{type_etablissement_id}", response_model=EtablissementProximite)
def update_etablissement_proximite(recensement_id: int, type_etablissement_id: int, etablissement_proximite_update: EtablissementProximiteUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_etablissement_proximite")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    etablissement_proximite = EnvironnementService.update_etablissement_proximite(db, recensement_id, type_etablissement_id, etablissement_proximite_update)
    if not etablissement_proximite:
        raise HTTPException(status_code=404, detail="Etablissement proximite not found")
    return etablissement_proximite

@router.delete("/etablissements-proximite/{recensement_id}/{type_etablissement_id}")
def delete_etablissement_proximite(recensement_id: int, type_etablissement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_etablissement_proximite")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    EnvironnementService.delete_etablissement_proximite(db, recensement_id, type_etablissement_id)
    return {"message": "Etablissement proximite deleted"}

@router.get("/ecoulements-produits/", response_model=List[EcoulementProduit])
def get_ecoulements_produits(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_ecoulements_produits recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return EnvironnementService.get_ecoulements_produits(db, recensement_id=recensement_id)

@router.get("/ecoulements-produits/{recensement_id}/{type_ecoulement_id}", response_model=EcoulementProduit)
def get_ecoulement_produit(recensement_id: int, type_ecoulement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_ecoulement_produit")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    ecoulement_produit = EnvironnementService.get_ecoulement_produit_by_id(db, recensement_id, type_ecoulement_id)
    if not ecoulement_produit:
        raise HTTPException(status_code=404, detail="Ecoulement produit not found")
    return ecoulement_produit

@router.post("/ecoulements-produits/", response_model=EcoulementProduit)
def create_ecoulement_produit(ecoulement_produit: EcoulementProduitCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_ecoulement_produit")
    RecensementService.assert_recensement_owner(db, ecoulement_produit.recensement_id, current_user.id, is_privileged(db, current_user))
    return EnvironnementService.create_ecoulement_produit(db, ecoulement_produit)

@router.put("/ecoulements-produits/{recensement_id}/{type_ecoulement_id}", response_model=EcoulementProduit)
def update_ecoulement_produit(recensement_id: int, type_ecoulement_id: int, ecoulement_produit_update: EcoulementProduitUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_ecoulement_produit")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    ecoulement_produit = EnvironnementService.update_ecoulement_produit(db, recensement_id, type_ecoulement_id, ecoulement_produit_update)
    if not ecoulement_produit:
        raise HTTPException(status_code=404, detail="Ecoulement produit not found")
    return ecoulement_produit

@router.delete("/ecoulements-produits/{recensement_id}/{type_ecoulement_id}")
def delete_ecoulement_produit(recensement_id: int, type_ecoulement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_ecoulement_produit")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    EnvironnementService.delete_ecoulement_produit(db, recensement_id, type_ecoulement_id)
    return {"message": "Ecoulement produit deleted"}

@router.get("/marches-produits/", response_model=List[MarcheProduit])
def get_marches_produits(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_marches_produits recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return EnvironnementService.get_marches_produits(db, recensement_id=recensement_id)

@router.get("/marches-produits/{recensement_id}/{type_marche_id}", response_model=MarcheProduit)
def get_marche_produit(recensement_id: int, type_marche_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_marche_produit")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    marche_produit = EnvironnementService.get_marche_produit_by_id(db, recensement_id, type_marche_id)
    if not marche_produit:
        raise HTTPException(status_code=404, detail="Marche produit not found")
    return marche_produit

@router.post("/marches-produits/", response_model=MarcheProduit)
def create_marche_produit(marche_produit: MarcheProduitCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_marche_produit")
    RecensementService.assert_recensement_owner(db, marche_produit.recensement_id, current_user.id, is_privileged(db, current_user))
    return EnvironnementService.create_marche_produit(db, marche_produit)

@router.put("/marches-produits/{recensement_id}/{type_marche_id}", response_model=MarcheProduit)
def update_marche_produit(recensement_id: int, type_marche_id: int, marche_produit_update: MarcheProduitUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_marche_produit")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    marche_produit = EnvironnementService.update_marche_produit(db, recensement_id, type_marche_id, marche_produit_update)
    if not marche_produit:
        raise HTTPException(status_code=404, detail="Marche produit not found")
    return marche_produit

@router.delete("/marches-produits/{recensement_id}/{type_marche_id}")
def delete_marche_produit(recensement_id: int, type_marche_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_marche_produit")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    EnvironnementService.delete_marche_produit(db, recensement_id, type_marche_id)
    return {"message": "Marche produit deleted"}

@router.get("/organisations-agricoles/", response_model=List[OrganisationAgricole])
def get_organisations_agricoles(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_organisations_agricoles recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return EnvironnementService.get_organisations_agricoles(db, recensement_id=recensement_id)

@router.get("/organisations-agricoles/{recensement_id}/{type_organisation_id}", response_model=OrganisationAgricole)
def get_organisation_agricole(recensement_id: int, type_organisation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_organisation_agricole")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    organisation_agricole = EnvironnementService.get_organisation_agricole_by_id(db, recensement_id, type_organisation_id)
    if not organisation_agricole:
        raise HTTPException(status_code=404, detail="Organisation agricole not found")
    return organisation_agricole

@router.post("/organisations-agricoles/", response_model=OrganisationAgricole)
def create_organisation_agricole(organisation_agricole: OrganisationAgricoleCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_organisation_agricole")
    RecensementService.assert_recensement_owner(db, organisation_agricole.recensement_id, current_user.id, is_privileged(db, current_user))
    return EnvironnementService.create_organisation_agricole(db, organisation_agricole)

@router.put("/organisations-agricoles/{recensement_id}/{type_organisation_id}", response_model=OrganisationAgricole)
def update_organisation_agricole(recensement_id: int, type_organisation_id: int, organisation_agricole_update: OrganisationAgricoleUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_organisation_agricole")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    organisation_agricole = EnvironnementService.update_organisation_agricole(db, recensement_id, type_organisation_id, organisation_agricole_update)
    if not organisation_agricole:
        raise HTTPException(status_code=404, detail="Organisation agricole not found")
    return organisation_agricole

@router.delete("/organisations-agricoles/{recensement_id}/{type_organisation_id}")
def delete_organisation_agricole(recensement_id: int, type_organisation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_organisation_agricole")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    EnvironnementService.delete_organisation_agricole(db, recensement_id, type_organisation_id)
    return {"message": "Organisation agricole deleted"}