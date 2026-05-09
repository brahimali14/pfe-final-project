import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.formation_agricole import FormationAgricole, FormationAgricoleCreate, FormationAgricoleUpdate
from app.services.references.formation_agricole_service import FormationAgricoleService

router = APIRouter(prefix="/formation_agricoles", tags=["formation_agricoles"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[FormationAgricole])
def get_formation_agricoles(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_formation_agricoles")
    formation_agricoles = FormationAgricoleService.get_formation_agricoles(db, skip=skip, limit=limit)
    return formation_agricoles


@router.get("/{formation_agricole_id}", response_model=FormationAgricole)
def get_formation_agricole(formation_agricole_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_formation_agricole")
    db_formation_agricole = FormationAgricoleService.get_formation_agricole(db, formation_agricole_id=formation_agricole_id)
    if db_formation_agricole is None:
        raise HTTPException(status_code=404, detail="FormationAgricole not found")
    return db_formation_agricole


@router.post("/", response_model=FormationAgricole)
def create_formation_agricole(formation_agricole: FormationAgricoleCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_formation_agricole")
    return FormationAgricoleService.create_formation_agricole(db=db, formation_agricole=formation_agricole)


@router.put("/{formation_agricole_id}", response_model=FormationAgricole)
def update_formation_agricole(formation_agricole_id: int, formation_agricole: FormationAgricoleUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_formation_agricole")
    db_formation_agricole = FormationAgricoleService.update_formation_agricole(db, formation_agricole_id=formation_agricole_id, formation_agricole_update=formation_agricole)
    if db_formation_agricole is None:
        raise HTTPException(status_code=404, detail="FormationAgricole not found")
    return db_formation_agricole


@router.delete("/{formation_agricole_id}")
def delete_formation_agricole(formation_agricole_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_formation_agricole")
    success = FormationAgricoleService.delete_formation_agricole(db, formation_agricole_id=formation_agricole_id)
    if not success:
        raise HTTPException(status_code=404, detail="FormationAgricole not found")
    return {"message": "FormationAgricole deleted successfully"}
