import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_telephone import TypeTelephone, TypeTelephoneCreate, TypeTelephoneUpdate
from app.services.references.type_telephone_service import TypeTelephoneService

router = APIRouter(prefix="/type_telephones", tags=["type_telephones"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeTelephone])
def get_type_telephones(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_telephones")
    type_telephones = TypeTelephoneService.get_type_telephones(db, skip=skip, limit=limit)
    return type_telephones


@router.get("/{type_telephone_id}", response_model=TypeTelephone)
def get_type_telephone(type_telephone_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_telephone")
    db_type_telephone = TypeTelephoneService.get_type_telephone(db, type_telephone_id=type_telephone_id)
    if db_type_telephone is None:
        raise HTTPException(status_code=404, detail="TypeTelephone not found")
    return db_type_telephone


@router.post("/", response_model=TypeTelephone)
def create_type_telephone(type_telephone: TypeTelephoneCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_telephone")
    return TypeTelephoneService.create_type_telephone(db=db, type_telephone=type_telephone)


@router.put("/{type_telephone_id}", response_model=TypeTelephone)
def update_type_telephone(type_telephone_id: int, type_telephone: TypeTelephoneUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_telephone")
    db_type_telephone = TypeTelephoneService.update_type_telephone(db, type_telephone_id=type_telephone_id, type_telephone_update=type_telephone)
    if db_type_telephone is None:
        raise HTTPException(status_code=404, detail="TypeTelephone not found")
    return db_type_telephone


@router.delete("/{type_telephone_id}")
def delete_type_telephone(type_telephone_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_telephone")
    success = TypeTelephoneService.delete_type_telephone(db, type_telephone_id=type_telephone_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeTelephone not found")
    return {"message": "TypeTelephone deleted successfully"}
