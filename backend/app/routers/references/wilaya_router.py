import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.wilaya import Wilaya, WilayaCreate, WilayaUpdate
from app.services.references.wilaya_service import WilayaService
from app.utils.spatial import parse_bbox

router = APIRouter(prefix="/wilayas", tags=["wilayas"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[Wilaya])
def get_wilayas(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_wilayas")
    wilayas = WilayaService.get_wilayas(db, skip=skip, limit=limit)
    return wilayas


@router.get("/geojson")
def get_wilayas_geojson(
    skip: int = 0,
    limit: int = 100,
    bbox: str | None = None,
    db: Session = Depends(get_db),
):
    logger.info("GET get_wilayas_geojson")
    parsed_bbox = parse_bbox(bbox)
    return WilayaService.get_wilayas_geojson(db, skip=skip, limit=limit, bbox=parsed_bbox)


@router.get("/{wilaya_id}", response_model=Wilaya)
def get_wilaya(wilaya_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_wilaya")
    db_wilaya = WilayaService.get_wilaya(db, wilaya_id=wilaya_id)
    if db_wilaya is None:
        raise HTTPException(status_code=404, detail="Wilaya not found")
    return db_wilaya


@router.get("/code/{code}", response_model=Wilaya)
def get_wilaya_by_code(code: str, db: Session = Depends(get_db)):
    logger.info(f"GET get_wilaya_by_code")
    db_wilaya = WilayaService.get_wilaya_by_code(db, code=code)
    if db_wilaya is None:
        raise HTTPException(status_code=404, detail="Wilaya not found")
    return db_wilaya


@router.post("/", response_model=Wilaya)
def create_wilaya(wilaya: WilayaCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_wilaya")
    # Check if code already exists
    existing_wilaya = WilayaService.get_wilaya_by_code(db, code=wilaya.code)
    if existing_wilaya:
        raise HTTPException(status_code=400, detail="Wilaya code already exists")
    return WilayaService.create_wilaya(db=db, wilaya=wilaya)


@router.put("/{wilaya_id}", response_model=Wilaya)
def update_wilaya(wilaya_id: int, wilaya: WilayaUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_wilaya")
    db_wilaya = WilayaService.update_wilaya(db, wilaya_id=wilaya_id, wilaya_update=wilaya)
    if db_wilaya is None:
        raise HTTPException(status_code=404, detail="Wilaya not found")
    return db_wilaya


@router.delete("/{wilaya_id}")
def delete_wilaya(wilaya_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_wilaya")
    success = WilayaService.delete_wilaya(db, wilaya_id=wilaya_id)
    if not success:
        raise HTTPException(status_code=404, detail="Wilaya not found")
    return {"message": "Wilaya deleted successfully"}