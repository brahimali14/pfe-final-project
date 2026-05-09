import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.references.type_financement_service import TypeFinancementService
from app.schemas.references.type_financement_schema import TypeFinancement, TypeFinancementCreate, TypeFinancementUpdate

router = APIRouter(prefix="/type_financements", tags=["type_financements"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=List[TypeFinancement])
def get_type_financements(db: Session = Depends(get_db)):
    logger.info(f"GET get_type_financements")
    return TypeFinancementService.get_type_financements(db)

@router.get("/{type_financement_id}", response_model=TypeFinancement)
def get_type_financement(type_financement_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_financement")
    type_financement = TypeFinancementService.get_type_financement_by_id(db, type_financement_id)
    if not type_financement:
        raise HTTPException(status_code=404, detail="Type financement not found")
    return type_financement

@router.post("/", response_model=TypeFinancement)
def create_type_financement(type_financement: TypeFinancementCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_financement")
    return TypeFinancementService.create_type_financement(db, type_financement)

@router.put("/{type_financement_id}", response_model=TypeFinancement)
def update_type_financement(type_financement_id: int, type_financement_update: TypeFinancementUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_financement")
    type_financement = TypeFinancementService.update_type_financement(db, type_financement_id, type_financement_update)
    if not type_financement:
        raise HTTPException(status_code=404, detail="Type financement not found")
    return type_financement

@router.delete("/{type_financement_id}")
def delete_type_financement(type_financement_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_financement")
    TypeFinancementService.delete_type_financement(db, type_financement_id)
    return {"message": "Type financement deleted"}