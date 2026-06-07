import logging
from typing import List, Optional
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.config.database import get_db
from app.models.exploitations.exploitations import Exploitation
from app.models.recensements.recensement import Recensement, RecensementCampagne

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sig", tags=["sig"])


# ─── Schemas ──────────────────────────────────────────────────────
from pydantic import BaseModel


class ExploitationMapItem(BaseModel):
    id: int
    exploitant_id: int
    commune_id: int
    nom_exploitation_fr: Optional[str] = None
    nom_exploitation_ar: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    superficie_batie: Optional[Decimal] = None
    superficie_non_batie: Optional[Decimal] = None
    statut_juridique: Optional[str] = None
    activite: Optional[str] = None
    exploitant_prenom: Optional[str] = None
    exploitant_nom: Optional[str] = None
    commune_fr: Optional[str] = None
    commune_ar: Optional[str] = None
    wilaya_fr: Optional[str] = None
    wilaya_ar: Optional[str] = None

    class Config:
        from_attributes = True


class RecensementMapItem(BaseModel):
    id: int
    exploitation_id: int
    campagne_id: int
    date_recensement: Optional[str] = None
    status: Optional[str] = None
    campagne: Optional[str] = None
    annee: Optional[int] = None
    exploitation: Optional[str] = None


# ═══════════════════════════════════════════════════════════════════
#  GET /api/sig/exploitations — map-safe exploitations with joins
# ═══════════════════════════════════════════════════════════════════
@router.get("/exploitations", response_model=List[ExploitationMapItem])
def get_sig_exploitations(
    commune_id: Optional[int] = None,
    wilaya_id: Optional[int] = None,
    limit: int = Query(default=200, le=1000),
    skip: int = 0,
    db: Session = Depends(get_db),
):
    from app.models.references.commune import Commune
    from app.models.references.wilaya import Wilaya

    q = db.query(Exploitation, Commune, Wilaya)
    q = q.join(Commune, Commune.id == Exploitation.commune_id)
    q = q.join(Wilaya, Wilaya.id == Commune.wilaya_id)

    if commune_id is not None:
        q = q.filter(Exploitation.commune_id == commune_id)
    if wilaya_id is not None:
        q = q.filter(Commune.wilaya_id == wilaya_id)

    q = q.order_by(Exploitation.id).offset(skip).limit(limit)

    items = []
    for row, com, wil in q.all():
        sj = row.statut_juridique
        act = row.activite_exploitation
        explt = row.exploitant
        items.append(ExploitationMapItem(
            id=row.id,
            exploitant_id=row.exploitant_id,
            commune_id=row.commune_id,
            nom_exploitation_fr=row.nom_exploitation_fr,
            nom_exploitation_ar=row.nom_exploitation_ar,
            latitude=row.latitude,
            longitude=row.longitude,
            superficie_batie=row.superficie_batie,
            superficie_non_batie=row.superficie_non_batie,
            statut_juridique=sj.nom_fr if sj else None,
            activite=act.nom_fr if act else None,
            exploitant_prenom=explt.prenom_fr if explt else None,
            exploitant_nom=explt.nom_fr if explt else None,
            commune_fr=com.nom_fr,
            commune_ar=com.nom_ar,
            wilaya_fr=wil.nom_fr,
            wilaya_ar=wil.nom_ar,
        ))
    return items


# ═══════════════════════════════════════════════════════════════════
#  GET /api/sig/recensements — recensements filtered by exploitation
# ═══════════════════════════════════════════════════════════════════
@router.get("/recensements", response_model=List[RecensementMapItem])
def get_sig_recensements(
    exploitation_id: Optional[int] = None,
    campagne_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    q = db.query(
        Recensement.id,
        Recensement.exploitation_id,
        Recensement.campagne_id,
        Recensement.date_recensement,
        RecensementCampagne.nom_fr.label("campagne_nom"),
        RecensementCampagne.annee,
    ).join(
        RecensementCampagne, RecensementCampagne.id == Recensement.campagne_id
    ).order_by(Recensement.id)

    if exploitation_id is not None:
        q = q.filter(Recensement.exploitation_id == exploitation_id)
    if campagne_id is not None:
        q = q.filter(Recensement.campagne_id == campagne_id)

    rows = q.all()
    return [
        RecensementMapItem(
            id=r.id,
            exploitation_id=r.exploitation_id,
            campagne_id=r.campagne_id,
            date_recensement=str(r.date_recensement) if r.date_recensement else None,
            campagne=r.campagne_nom,
            annee=r.annee,
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════
#  GET /api/sig/recensements/{rec_id}/details — aggregated details
# ═══════════════════════════════════════════════════════════════════
@router.get("/recensements/{rec_id}/details")
def get_sig_recensement_details(rec_id: int, db: Session = Depends(get_db)):
    rec = db.execute(
        text("""
            SELECT r.id, r.date_recensement, r.status_id,
                   e.nom_exploitation_fr AS exploitation,
                   rc.nom_fr AS campagne, rc.annee,
                   rs.nom_fr AS status
            FROM recensements r
            JOIN recensement_campagne rc ON rc.id = r.campagne_id
            JOIN exploitations e         ON e.id  = r.exploitation_id
            LEFT JOIN recensement_status rs ON rs.id = r.status_id
            WHERE r.id = :rid
        """),
        {"rid": rec_id},
    ).mappings().first()

    if not rec:
        raise HTTPException(404, "Recensement introuvable")

    def fetch_list(sql, **params):
        return [dict(r) for r in db.execute(text(sql), params).mappings().all()]

    def fetch_one(sql, **params):
        r = db.execute(text(sql), params).mappings().first()
        return dict(r) if r else None

    return {
        "recensement": dict(rec),
        "superficies": fetch_list(
            "SELECT ts.nom_fr AS type, s.surface_sec, s.surface_irrigue "
            "FROM superficies s JOIN type_superficie ts ON ts.id=s.type_superficie_id "
            "WHERE s.recensement_id=:rid", rid=rec_id
        ),
        "cultures": fetch_list(
            "SELECT tc.nom_fr AS type, c.surface_sec, c.surface_irrigue, c.surface_intercalaire "
            "FROM cultures c JOIN type_culture tc ON tc.id=c.type_culture_id "
            "WHERE c.recensement_id=:rid", rid=rec_id
        ),
        "arbres": fetch_list(
            "SELECT ta.nom_fr AS type, a.nombre "
            "FROM arbres a JOIN type_arbre ta ON ta.id=a.type_arbre_id "
            "WHERE a.recensement_id=:rid", rid=rec_id
        ),
        "cheptel": fetch_list(
            "SELECT at.nom_fr AS animal, ch.nombre_total, ch.nb_femelle "
            "FROM cheptel ch JOIN type_animal at ON at.id=ch.animal_type_id "
            "WHERE ch.recensement_id=:rid", rid=rec_id
        ),
        "bovins": fetch_list(
            "SELECT cb.nom_fr AS categorie, b.nombre "
            "FROM bovins b JOIN categorie_bovin cb ON cb.id=b.categorie_bovin_id "
            "WHERE b.recensement_id=:rid", rid=rec_id
        ),
        "aviculture": fetch_list(
            "SELECT tv.nom_fr AS type, av.nb_ponte, av.nb_chaire "
            "FROM aviculture av JOIN type_aviculture tv ON tv.id=av.type_aviculture_id "
            "WHERE av.recensement_id=:rid", rid=rec_id
        ),
        "apiculture": fetch_list(
            "SELECT tr.nom_fr AS ruche, ap.nb_ruches_total, ap.nb_ruches_pleine "
            "FROM apiculture ap JOIN type_ruche tr ON tr.id=ap.type_ruche_id "
            "WHERE ap.recensement_id=:rid", rid=rec_id
        ),
        "batiments": fetch_list(
            "SELECT tb.nom_fr AS type, b.nombre, b.surface "
            "FROM batiments b JOIN type_batiment tb ON tb.id=b.type_batiment_id "
            "WHERE b.recensement_id=:rid", rid=rec_id
        ),
        "materiels": fetch_list(
            "SELECT tm.nom_fr AS type, m.nombre "
            "FROM materiels m JOIN type_materiel tm ON tm.id=m.type_materiel_id "
            "WHERE m.recensement_id=:rid", rid=rec_id
        ),
        "main_oeuvre": fetch_list(
            "SELECT tt.nom_fr AS travail, sx.nom_fr AS sexe, tp.nom_fr AS temps, mo.nb "
            "FROM main_oeuvre mo "
            "JOIN type_travail tt ON tt.id=mo.type_travail_id "
            "JOIN sexe sx ON sx.id=mo.sexe_id "
            "JOIN type_temps_travail tp ON tp.id=mo.type_temps_id "
            "WHERE mo.recensement_id=:rid", rid=rec_id
        ),
        "menage_agricole": fetch_one(
            "SELECT nb_personnes, nb_adultes, nb_enfants "
            "FROM menage_agricole WHERE recensement_id=:rid", rid=rec_id
        ),
        "ouvrages_eau": fetch_list(
            "SELECT to2.nom_fr AS type, oe.nombre "
            "FROM ouvrages_eau oe JOIN type_ouvrage_eau to2 ON to2.id=oe.type_ouvrage_id "
            "WHERE oe.recensement_id=:rid", rid=rec_id
        ),
        "irrigation": fetch_list(
            "SELECT mi.nom_fr AS mode, ir.surface "
            "FROM irrigation ir JOIN mode_irrigation mi ON mi.id=ir.mode_irrigation_id "
            "WHERE ir.recensement_id=:rid", rid=rec_id
        ),
        "intrants": fetch_one(
            "SELECT * FROM intrants WHERE recensement_id=:rid", rid=rec_id
        ),
    }
