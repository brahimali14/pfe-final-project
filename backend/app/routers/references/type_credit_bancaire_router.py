import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.references.type_credit_bancaire_service import TypeCreditBancaireService
from app.schemas.references.type_credit_bancaire_schema import TypeCreditBancaire, TypeCreditBancaireCreate, TypeCreditBancaireUpdate

router = APIRouter(prefix="/type_credit_bancaires", tags=["type_credit_bancaires"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=List[TypeCreditBancaire])
def get_type_credit_bancaires(db: Session = Depends(get_db)):
    logger.info(f"GET get_type_credit_bancaires")
    return TypeCreditBancaireService.get_type_credit_bancaires(db)

@router.get("/{type_credit_bancaire_id}", response_model=TypeCreditBancaire)
def get_type_credit_bancaire(type_credit_bancaire_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_credit_bancaire")
    type_credit_bancaire = TypeCreditBancaireService.get_type_credit_bancaire_by_id(db, type_credit_bancaire_id)
    if not type_credit_bancaire:
        raise HTTPException(status_code=404, detail="Type credit bancaire not found")
    return type_credit_bancaire

@router.post("/", response_model=TypeCreditBancaire)
def create_type_credit_bancaire(type_credit_bancaire: TypeCreditBancaireCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_credit_bancaire")
    return TypeCreditBancaireService.create_type_credit_bancaire(db, type_credit_bancaire)

@router.put("/{type_credit_bancaire_id}", response_model=TypeCreditBancaire)
def update_type_credit_bancaire(type_credit_bancaire_id: int, type_credit_bancaire_update: TypeCreditBancaireUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_credit_bancaire")
    type_credit_bancaire = TypeCreditBancaireService.update_type_credit_bancaire(db, type_credit_bancaire_id, type_credit_bancaire_update)
    if not type_credit_bancaire:
        raise HTTPException(status_code=404, detail="Type credit bancaire not found")
    return type_credit_bancaire

@router.delete("/{type_credit_bancaire_id}")
def delete_type_credit_bancaire(type_credit_bancaire_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_credit_bancaire")
    TypeCreditBancaireService.delete_type_credit_bancaire(db, type_credit_bancaire_id)
    return {"message": "Type credit bancaire deleted"}