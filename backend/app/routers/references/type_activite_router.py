import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_activite import TypeActivite, TypeActiviteCreate, TypeActiviteUpdate
from app.services.references.type_activite_service import TypeActiviteService

router = APIRouter(prefix="/type_activites", tags=["type_activites"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeActivite])
def get_type_activites(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_activites")
    type_activites = TypeActiviteService.get_type_activites(db, skip=skip, limit=limit)
    return type_activites


@router.get("/{type_activite_id}", response_model=TypeActivite)
def get_type_activite(type_activite_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_activite")
    db_type_activite = TypeActiviteService.get_type_activite(db, type_activite_id=type_activite_id)
    if db_type_activite is None:
        raise HTTPException(status_code=404, detail="TypeActivite not found")
    return db_type_activite


@router.post("/", response_model=TypeActivite)
def create_type_activite(type_activite: TypeActiviteCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_activite")
    return TypeActiviteService.create_type_activite(db=db, type_activite=type_activite)


@router.put("/{type_activite_id}", response_model=TypeActivite)
def update_type_activite(type_activite_id: int, type_activite: TypeActiviteUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_activite")
    db_type_activite = TypeActiviteService.update_type_activite(db, type_activite_id=type_activite_id, type_activite_update=type_activite)
    if db_type_activite is None:
        raise HTTPException(status_code=404, detail="TypeActivite not found")
    return db_type_activite


@router.delete("/{type_activite_id}")
def delete_type_activite(type_activite_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_activite")
    success = TypeActiviteService.delete_type_activite(db, type_activite_id=type_activite_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeActivite not found")
    return {"message": "TypeActivite deleted successfully"}
