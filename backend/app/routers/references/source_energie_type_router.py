import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.source_energie_type import SourceEnergieType, SourceEnergieTypeCreate, SourceEnergieTypeUpdate
from app.services.references.source_energie_type_service import SourceEnergieTypeService

router = APIRouter(prefix="/source_energie_types", tags=["source_energie_types"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[SourceEnergieType])
def get_source_energie_types(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_source_energie_types")
    source_energie_types = SourceEnergieTypeService.get_source_energie_types(db, skip=skip, limit=limit)
    return source_energie_types


@router.get("/{source_energie_type_id}", response_model=SourceEnergieType)
def get_source_energie_type(source_energie_type_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_source_energie_type")
    db_source_energie_type = SourceEnergieTypeService.get_source_energie_type(db, source_energie_type_id=source_energie_type_id)
    if db_source_energie_type is None:
        raise HTTPException(status_code=404, detail="SourceEnergieType not found")
    return db_source_energie_type


@router.post("/", response_model=SourceEnergieType)
def create_source_energie_type(source_energie_type: SourceEnergieTypeCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_source_energie_type")
    return SourceEnergieTypeService.create_source_energie_type(db=db, source_energie_type=source_energie_type)


@router.put("/{source_energie_type_id}", response_model=SourceEnergieType)
def update_source_energie_type(source_energie_type_id: int, source_energie_type: SourceEnergieTypeUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_source_energie_type")
    db_source_energie_type = SourceEnergieTypeService.update_source_energie_type(db, source_energie_type_id=source_energie_type_id, source_energie_type_update=source_energie_type)
    if db_source_energie_type is None:
        raise HTTPException(status_code=404, detail="SourceEnergieType not found")
    return db_source_energie_type


@router.delete("/{source_energie_type_id}")
def delete_source_energie_type(source_energie_type_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_source_energie_type")
    success = SourceEnergieTypeService.delete_source_energie_type(db, source_energie_type_id=source_energie_type_id)
    if not success:
        raise HTTPException(status_code=404, detail="SourceEnergieType not found")
    return {"message": "SourceEnergieType deleted successfully"}
