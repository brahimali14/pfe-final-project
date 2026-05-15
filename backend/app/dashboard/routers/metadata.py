"""
routers/metadata.py — Group 9 (AgriDash)
GET /api/v1/dashboard/metadata/filters

Returns filter metadata for dynamic dropdown population:
    - campagnes: All years (ordered by year DESC)
    - wilayas: All wilayas ordered by code/id
    - communes: All communes (id, wilaya_id, name_fr, name_ar)
"""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.config.database import get_db

router = APIRouter(
    prefix="/metadata",
    tags=["Dashboard - Metadata / البيانات الوصفية"],
)


class MetadataItem(BaseModel):
    id: int
    name_fr: str
    name_ar: str


class CommuneItem(BaseModel):
    id: int
    wilaya_id: int
    name_fr: str
    name_ar: str


class MetadataFilters(BaseModel):
    campagnes: list[MetadataItem]
    wilayas: list[MetadataItem]
    communes: list[CommuneItem]
    categories_cultures: list[MetadataItem]
    types_animaux: list[MetadataItem]
    types_materiels: list[MetadataItem]
    types_batiments: list[MetadataItem]
    statuts_recensement: list[MetadataItem]
    niveaux_instruction: list[MetadataItem]
    natures_exploitant: list[MetadataItem]
    types_sources: list[MetadataItem]


@router.get("/filters", response_model=MetadataFilters)
def get_filter_metadata(db: Session = Depends(get_db)):
    """
    Returns all filter metadata for dynamic dropdown population.
    - campagnes: Ordered by year DESC (most recent first)
    - wilayas: Ordered by code/id (1, 2, 3...)
    - communes: Grouped by wilaya via wilaya_id
    """
    # Campagnes - ordered by year DESC
    campagnes = db.execute(text(
        "SELECT id, annee, COALESCE(nom_fr, '') as name_fr, COALESCE(nom_ar, '') as name_ar FROM recensement_campagne ORDER BY annee DESC"
    )).fetchall()

    # Wilayas - ordered strictly by code
    wilayas = db.execute(text(
        "SELECT id, code, COALESCE(nom_fr, '') as name_fr, COALESCE(nom_ar, '') as name_ar FROM wilayas ORDER BY code::integer"
    )).fetchall()

    # Communes - ordered by wilaya_id, then id
    communes = db.execute(text(
        "SELECT id, wilaya_id, COALESCE(nom_fr, '') as name_fr, COALESCE(nom_ar, '') as name_ar FROM communes ORDER BY wilaya_id, id"
    )).fetchall()

    def get_lookup(table):
        return db.execute(text(f"SELECT id, COALESCE(nom_fr, '') as name_fr, COALESCE(nom_ar, '') as name_ar FROM {table} ORDER BY id")).fetchall()

    return MetadataFilters(
        campagnes=[MetadataItem(id=r.id, name_fr=str(r.name_fr or r.annee), name_ar=str(r.name_ar or r.annee)) for r in campagnes],
        wilayas=[MetadataItem(id=r.id, name_fr=f"{r.code} - {r.name_fr}", name_ar=f"{r.code} - {r.name_ar}") for r in wilayas],
        communes=[CommuneItem(id=r.id, wilaya_id=r.wilaya_id, name_fr=r.name_fr, name_ar=r.name_ar) for r in communes],
        categories_cultures=[MetadataItem(id=r.id, name_fr=r.name_fr, name_ar=r.name_ar) for r in get_lookup("categorie_culture")],
        types_animaux=[MetadataItem(id=r.id, name_fr=r.name_fr, name_ar=r.name_ar) for r in get_lookup("type_animal")],
        types_materiels=[MetadataItem(id=r.id, name_fr=r.name_fr, name_ar=r.name_ar) for r in get_lookup("type_materiel")],
        types_batiments=[MetadataItem(id=r.id, name_fr=r.name_fr, name_ar=r.name_ar) for r in get_lookup("type_batiment")],
        statuts_recensement=[MetadataItem(id=r.id, name_fr=r.name_fr, name_ar=r.name_ar) for r in get_lookup("recensement_status")],
        niveaux_instruction=[MetadataItem(id=r.id, name_fr=r.name_fr, name_ar=r.name_ar) for r in get_lookup("niveau_instruction")],
        natures_exploitant=[MetadataItem(id=r.id, name_fr=r.name_fr, name_ar=r.name_ar) for r in get_lookup("nature_exploitant")],
        types_sources=[MetadataItem(id=r.id, name_fr=r.name_fr, name_ar=r.name_ar) for r in get_lookup("source_energie_type")],
    )
