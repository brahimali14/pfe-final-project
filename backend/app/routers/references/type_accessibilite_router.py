import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_accessibilite import TypeAccessibilite, TypeAccessibiliteCreate, TypeAccessibiliteUpdate
from app.services.references.type_accessibilite_service import TypeAccessibiliteService

router = APIRouter(prefix="/type_accessibilites", tags=["type_accessibilites"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeAccessibilite])
def get_type_accessibilites(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_accessibilites")
    type_accessibilites = TypeAccessibiliteService.get_type_accessibilites(db, skip=skip, limit=limit)
    return type_accessibilites


@router.get("/{type_accessibilite_id}", response_model=TypeAccessibilite)
def get_type_accessibilite(type_accessibilite_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_accessibilite")
    db_type_accessibilite = TypeAccessibiliteService.get_type_accessibilite(db, type_accessibilite_id=type_accessibilite_id)
    if db_type_accessibilite is None:
        raise HTTPException(status_code=404, detail="TypeAccessibilite not found")
    return db_type_accessibilite


@router.post("/", response_model=TypeAccessibilite)
def create_type_accessibilite(type_accessibilite: TypeAccessibiliteCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_accessibilite")
    return TypeAccessibiliteService.create_type_accessibilite(db=db, type_accessibilite=type_accessibilite)


@router.put("/{type_accessibilite_id}", response_model=TypeAccessibilite)
def update_type_accessibilite(type_accessibilite_id: int, type_accessibilite: TypeAccessibiliteUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_accessibilite")
    db_type_accessibilite = TypeAccessibiliteService.update_type_accessibilite(db, type_accessibilite_id=type_accessibilite_id, type_accessibilite_update=type_accessibilite)
    if db_type_accessibilite is None:
        raise HTTPException(status_code=404, detail="TypeAccessibilite not found")
    return db_type_accessibilite


@router.delete("/{type_accessibilite_id}")
def delete_type_accessibilite(type_accessibilite_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_accessibilite")
    success = TypeAccessibiliteService.delete_type_accessibilite(db, type_accessibilite_id=type_accessibilite_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeAccessibilite not found")
    return {"message": "TypeAccessibilite deleted successfully"}
