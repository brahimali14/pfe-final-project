import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.core.rbac import is_privileged
from app.services.recensements.financement_service import FinancementService
from app.services.recensements.recensement_service import RecensementService
from app.schemas.recensements.financement_schema import Financement, FinancementCreate, FinancementUpdate, CreditBancaire, CreditBancaireCreate, CreditBancaireUpdate, SoutienPublic, SoutienPublicCreate, SoutienPublicUpdate

router = APIRouter(prefix="", tags=["financements"])
logger = logging.getLogger(__name__)



@router.get("/financements/", response_model=List[Financement])
def get_financements(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_financements recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return FinancementService.get_financements(db, recensement_id=recensement_id)

@router.get("/financements/{recensement_id}/{type_financement_id}", response_model=Financement)
def get_financement(recensement_id: int, type_financement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_financement")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    financement = FinancementService.get_financement_by_id(db, recensement_id, type_financement_id)
    if not financement:
        raise HTTPException(status_code=404, detail="Financement not found")
    return financement

@router.post("/financements/", response_model=Financement)
def create_financement(financement: FinancementCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_financement")
    RecensementService.assert_recensement_owner(db, financement.recensement_id, current_user.id, is_privileged(db, current_user))
    return FinancementService.create_financement(db, financement)

@router.put("/financements/{recensement_id}/{type_financement_id}", response_model=Financement)
def update_financement(recensement_id: int, type_financement_id: int, financement_update: FinancementUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_financement")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    financement = FinancementService.update_financement(db, recensement_id, type_financement_id, financement_update)
    if not financement:
        raise HTTPException(status_code=404, detail="Financement not found")
    return financement

@router.delete("/financements/{recensement_id}/{type_financement_id}")
def delete_financement(recensement_id: int, type_financement_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_financement")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    FinancementService.delete_financement(db, recensement_id, type_financement_id)
    return {"message": "Financement deleted"}

@router.get("/credit-bancaire/", response_model=List[CreditBancaire])
def get_credit_bancaires(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_credit_bancaires recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return FinancementService.get_credit_bancaires(db, recensement_id=recensement_id)

@router.get("/credit-bancaire/{recensement_id}/{type_credit_id}", response_model=CreditBancaire)
def get_credit_bancaire(recensement_id: int, type_credit_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_credit_bancaire")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    credit_bancaire = FinancementService.get_credit_bancaire_by_id(db, recensement_id, type_credit_id)
    if not credit_bancaire:
        raise HTTPException(status_code=404, detail="Credit bancaire not found")
    return credit_bancaire

@router.post("/credit-bancaire/", response_model=CreditBancaire)
def create_credit_bancaire(credit_bancaire: CreditBancaireCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_credit_bancaire")
    RecensementService.assert_recensement_owner(db, credit_bancaire.recensement_id, current_user.id, is_privileged(db, current_user))
    return FinancementService.create_credit_bancaire(db, credit_bancaire)

@router.put("/credit-bancaire/{recensement_id}/{type_credit_id}", response_model=CreditBancaire)
def update_credit_bancaire(recensement_id: int, type_credit_id: int, credit_bancaire_update: CreditBancaireUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_credit_bancaire")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    credit_bancaire = FinancementService.update_credit_bancaire(db, recensement_id, type_credit_id, credit_bancaire_update)
    if not credit_bancaire:
        raise HTTPException(status_code=404, detail="Credit bancaire not found")
    return credit_bancaire

@router.delete("/credit-bancaire/{recensement_id}/{type_credit_id}")
def delete_credit_bancaire(recensement_id: int, type_credit_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_credit_bancaire")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    FinancementService.delete_credit_bancaire(db, recensement_id, type_credit_id)
    return {"message": "Credit bancaire deleted"}

@router.get("/soutien-public/", response_model=List[SoutienPublic])
def get_soutien_publics(
    recensement_id: int = Query(..., ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"GET get_soutien_publics recensement_id={recensement_id}")
    privileged = is_privileged(db, current_user)
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, privileged)
    return FinancementService.get_soutien_publics(db, recensement_id=recensement_id)

@router.get("/soutien-public/{recensement_id}/{type_soutien_id}", response_model=SoutienPublic)
def get_soutien_public(recensement_id: int, type_soutien_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("GET get_soutien_public")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    soutien_public = FinancementService.get_soutien_public_by_id(db, recensement_id, type_soutien_id)
    if not soutien_public:
        raise HTTPException(status_code=404, detail="Soutien public not found")
    return soutien_public

@router.post("/soutien-public/", response_model=SoutienPublic)
def create_soutien_public(soutien_public: SoutienPublicCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("POST create_soutien_public")
    RecensementService.assert_recensement_owner(db, soutien_public.recensement_id, current_user.id, is_privileged(db, current_user))
    return FinancementService.create_soutien_public(db, soutien_public)

@router.put("/soutien-public/{recensement_id}/{type_soutien_id}", response_model=SoutienPublic)
def update_soutien_public(recensement_id: int, type_soutien_id: int, soutien_public_update: SoutienPublicUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("PUT update_soutien_public")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    soutien_public = FinancementService.update_soutien_public(db, recensement_id, type_soutien_id, soutien_public_update)
    if not soutien_public:
        raise HTTPException(status_code=404, detail="Soutien public not found")
    return soutien_public

@router.delete("/soutien-public/{recensement_id}/{type_soutien_id}")
def delete_soutien_public(recensement_id: int, type_soutien_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info("DELETE delete_soutien_public")
    RecensementService.assert_recensement_owner(db, recensement_id, current_user.id, is_privileged(db, current_user))
    FinancementService.delete_soutien_public(db, recensement_id, type_soutien_id)
    return {"message": "Soutien public deleted"}
