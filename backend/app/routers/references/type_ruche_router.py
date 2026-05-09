import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_ruche import TypeRuche, TypeRucheCreate, TypeRucheUpdate
from app.services.references.type_ruche_service import TypeRucheService

router = APIRouter(prefix="/type_ruches", tags=["type_ruches"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeRuche])
def get_type_ruches(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_ruches")
    type_ruches = TypeRucheService.get_type_ruches(db, skip=skip, limit=limit)
    return type_ruches


@router.get("/{type_ruche_id}", response_model=TypeRuche)
def get_type_ruche(type_ruche_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_ruche")
    db_type_ruche = TypeRucheService.get_type_ruche(db, type_ruche_id=type_ruche_id)
    if db_type_ruche is None:
        raise HTTPException(status_code=404, detail="TypeRuche not found")
    return db_type_ruche


@router.post("/", response_model=TypeRuche)
def create_type_ruche(type_ruche: TypeRucheCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_ruche")
    return TypeRucheService.create_type_ruche(db=db, type_ruche=type_ruche)


@router.put("/{type_ruche_id}", response_model=TypeRuche)
def update_type_ruche(type_ruche_id: int, type_ruche: TypeRucheUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_ruche")
    db_type_ruche = TypeRucheService.update_type_ruche(db, type_ruche_id=type_ruche_id, type_ruche_update=type_ruche)
    if db_type_ruche is None:
        raise HTTPException(status_code=404, detail="TypeRuche not found")
    return db_type_ruche


@router.delete("/{type_ruche_id}")
def delete_type_ruche(type_ruche_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_ruche")
    success = TypeRucheService.delete_type_ruche(db, type_ruche_id=type_ruche_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeRuche not found")
    return {"message": "TypeRuche deleted successfully"}
