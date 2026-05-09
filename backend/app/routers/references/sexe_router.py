import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.sexe import Sexe, SexeCreate, SexeUpdate
from app.services.references.sexe_service import SexeService

router = APIRouter(prefix="/sexes", tags=["sexes"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[Sexe])
def get_sexes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_sexes")
    sexes = SexeService.get_sexes(db, skip=skip, limit=limit)
    return sexes


@router.get("/{sexe_id}", response_model=Sexe)
def get_sexe(sexe_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_sexe")
    db_sexe = SexeService.get_sexe(db, sexe_id=sexe_id)
    if db_sexe is None:
        raise HTTPException(status_code=404, detail="Sexe not found")
    return db_sexe


@router.post("/", response_model=Sexe)
def create_sexe(sexe: SexeCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_sexe")
    return SexeService.create_sexe(db=db, sexe=sexe)


@router.put("/{sexe_id}", response_model=Sexe)
def update_sexe(sexe_id: int, sexe: SexeUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_sexe")
    db_sexe = SexeService.update_sexe(db, sexe_id=sexe_id, sexe_update=sexe)
    if db_sexe is None:
        raise HTTPException(status_code=404, detail="Sexe not found")
    return db_sexe


@router.delete("/{sexe_id}")
def delete_sexe(sexe_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_sexe")
    success = SexeService.delete_sexe(db, sexe_id=sexe_id)
    if not success:
        raise HTTPException(status_code=404, detail="Sexe not found")
    return {"message": "Sexe deleted successfully"}
