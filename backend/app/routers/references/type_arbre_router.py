import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_arbre import TypeArbre, TypeArbreCreate, TypeArbreUpdate
from app.services.references.type_arbre_service import TypeArbreService

router = APIRouter(prefix="/type_arbres", tags=["type_arbres"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeArbre])
def get_type_arbres(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_arbres")
    type_arbres = TypeArbreService.get_type_arbres(db, skip=skip, limit=limit)
    return type_arbres


@router.get("/{type_arbre_id}", response_model=TypeArbre)
def get_type_arbre(type_arbre_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_arbre")
    db_type_arbre = TypeArbreService.get_type_arbre(db, type_arbre_id=type_arbre_id)
    if db_type_arbre is None:
        raise HTTPException(status_code=404, detail="TypeArbre not found")
    return db_type_arbre


@router.post("/", response_model=TypeArbre)
def create_type_arbre(type_arbre: TypeArbreCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_arbre")
    return TypeArbreService.create_type_arbre(db=db, type_arbre=type_arbre)


@router.put("/{type_arbre_id}", response_model=TypeArbre)
def update_type_arbre(type_arbre_id: int, type_arbre: TypeArbreUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_arbre")
    db_type_arbre = TypeArbreService.update_type_arbre(db, type_arbre_id=type_arbre_id, type_arbre_update=type_arbre)
    if db_type_arbre is None:
        raise HTTPException(status_code=404, detail="TypeArbre not found")
    return db_type_arbre


@router.delete("/{type_arbre_id}")
def delete_type_arbre(type_arbre_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_arbre")
    success = TypeArbreService.delete_type_arbre(db, type_arbre_id=type_arbre_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeArbre not found")
    return {"message": "TypeArbre deleted successfully"}
