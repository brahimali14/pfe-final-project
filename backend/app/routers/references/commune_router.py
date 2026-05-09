import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.commune import Commune, CommuneCreate, CommuneUpdate
from app.services.references.commune_service import CommuneService
from app.services.references.wilaya_service import WilayaService
from app.utils.spatial import parse_bbox

router = APIRouter(prefix="/communes", tags=["communes"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[Commune])
def get_communes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_communes")
    communes = CommuneService.get_communes(db, skip=skip, limit=limit)
    return communes


@router.get("/geojson")
def get_communes_geojson(
    skip: int = 0,
    limit: int = 100,
    wilaya_id: int | None = None,
    bbox: str | None = None,
    db: Session = Depends(get_db),
):
    logger.info("GET get_communes_geojson")
    parsed_bbox = parse_bbox(bbox)
    if wilaya_id is not None:
        wilaya = WilayaService.get_wilaya(db, wilaya_id=wilaya_id)
        if not wilaya:
            raise HTTPException(status_code=404, detail="Wilaya not found")
    return CommuneService.get_communes_geojson(
        db,
        skip=skip,
        limit=limit,
        wilaya_id=wilaya_id,
        bbox=parsed_bbox,
    )


@router.get("/{commune_id}", response_model=Commune)
def get_commune(commune_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_commune")
    db_commune = CommuneService.get_commune(db, commune_id=commune_id)
    if db_commune is None:
        raise HTTPException(status_code=404, detail="Commune not found")
    return db_commune


@router.get("/wilaya/{wilaya_id}", response_model=List[Commune])
def get_communes_by_wilaya(wilaya_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_communes_by_wilaya")
    # Check if wilaya exists
    wilaya = WilayaService.get_wilaya(db, wilaya_id=wilaya_id)
    if not wilaya:
        raise HTTPException(status_code=404, detail="Wilaya not found")
    communes = CommuneService.get_communes_by_wilaya(db, wilaya_id=wilaya_id)
    return communes


@router.post("/", response_model=Commune)
def create_commune(commune: CommuneCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_commune")
    # Check if wilaya exists
    wilaya = WilayaService.get_wilaya(db, wilaya_id=commune.wilaya_id)
    if not wilaya:
        raise HTTPException(status_code=404, detail="Wilaya not found")
    return CommuneService.create_commune(db=db, commune=commune)


@router.put("/{commune_id}", response_model=Commune)
def update_commune(commune_id: int, commune: CommuneUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_commune")
    # If wilaya_id is being updated, check if it exists
    if commune.wilaya_id is not None:
        wilaya = WilayaService.get_wilaya(db, wilaya_id=commune.wilaya_id)
        if not wilaya:
            raise HTTPException(status_code=404, detail="Wilaya not found")

    db_commune = CommuneService.update_commune(db, commune_id=commune_id, commune_update=commune)
    if db_commune is None:
        raise HTTPException(status_code=404, detail="Commune not found")
    return db_commune


@router.delete("/{commune_id}")
def delete_commune(commune_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_commune")
    success = CommuneService.delete_commune(db, commune_id=commune_id)
    if not success:
        raise HTTPException(status_code=404, detail="Commune not found")
    return {"message": "Commune deleted successfully"}