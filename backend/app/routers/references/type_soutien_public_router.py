import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.references.type_soutien_public_service import TypeSoutienPublicService
from app.schemas.references.type_soutien_public_schema import TypeSoutienPublic, TypeSoutienPublicCreate, TypeSoutienPublicUpdate

router = APIRouter(prefix="/type_soutien_publics", tags=["type_soutien_publics"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=List[TypeSoutienPublic])
def get_type_soutien_publics(db: Session = Depends(get_db)):
    logger.info(f"GET get_type_soutien_publics")
    return TypeSoutienPublicService.get_type_soutien_publics(db)

@router.get("/{type_soutien_public_id}", response_model=TypeSoutienPublic)
def get_type_soutien_public(type_soutien_public_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_soutien_public")
    type_soutien_public = TypeSoutienPublicService.get_type_soutien_public_by_id(db, type_soutien_public_id)
    if not type_soutien_public:
        raise HTTPException(status_code=404, detail="Type soutien public not found")
    return type_soutien_public

@router.post("/", response_model=TypeSoutienPublic)
def create_type_soutien_public(type_soutien_public: TypeSoutienPublicCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_soutien_public")
    return TypeSoutienPublicService.create_type_soutien_public(db, type_soutien_public)

@router.put("/{type_soutien_public_id}", response_model=TypeSoutienPublic)
def update_type_soutien_public(type_soutien_public_id: int, type_soutien_public_update: TypeSoutienPublicUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_soutien_public")
    type_soutien_public = TypeSoutienPublicService.update_type_soutien_public(db, type_soutien_public_id, type_soutien_public_update)
    if not type_soutien_public:
        raise HTTPException(status_code=404, detail="Type soutien public not found")
    return type_soutien_public

@router.delete("/{type_soutien_public_id}")
def delete_type_soutien_public(type_soutien_public_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_soutien_public")
    TypeSoutienPublicService.delete_type_soutien_public(db, type_soutien_public_id)
    return {"message": "Type soutien public deleted"}