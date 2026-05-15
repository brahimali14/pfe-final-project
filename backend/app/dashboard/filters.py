"""
filters.py — Group 9 (AgriDash)
Global filter dependency injected into every dashboard endpoint.

"""

from __future__ import annotations

from typing import Optional

from fastapi import Query
from pydantic import BaseModel


# ══════════════════════════════════════════════════════════════════════════════
# DATA CLASS
# ══════════════════════════════════════════════════════════════════════════════


class DashboardFilters(BaseModel):
    """
    Global filter state applied to every dashboard query.

    All fields are optional; when None the filter is omitted from WHERE.

    JOIN chain assumed by build_where():
        FROM [agriculture_table]
        JOIN recensements  r  ON [table].recensement_id = r.id
        JOIN exploitations e  ON r.exploitation_id      = e.id
        JOIN communes      co ON e.commune_id            = co.id
        JOIN wilayas       w  ON co.wilaya_id            = w.id
    """

    campagne_id: Optional[int] = None
    """ID of the recensement campaign (recensement_campagne.id)."""

    wilaya_id: Optional[int] = None
    """ID of the wilaya to restrict results to (wilayas.id → communes.wilaya_id)."""

    commune_id: Optional[int] = None
    """ID of the commune to restrict results to (communes.id → exploitations.commune_id)."""

    # Cultures
    categorie_id: Optional[int] = None
    """Filter cultures by type_culture.categorie_id."""
    has_intrants: Optional[bool] = None
    """Filter exploitations having any intrants (semences_certifiees OR engrais_chimiques OR pesticides)."""

    # Cheptel
    animal_type: Optional[str] = None
    """Filter cheptel by animal_type.nom_fr (ILIKE)."""
    categorie_animal: Optional[str] = None
    """Filter cheptel by animal category (via bovins, ovins, etc. tables)."""

    # Irrigation
    type_source_id: Optional[int] = None
    """Filter by source of energy (sources_energie.type_source_id)."""
    has_ouvrages: Optional[bool] = None
    """Filter exploitations having at least one ouvrage_eau."""

    # Infrastructure
    type_materiel_id: Optional[int] = None
    """Filter materiels by type_materiel.id."""
    type_batiment_id: Optional[int] = None
    """Filter batiments by type_batiment.id."""

    # Exploitants
    sexe: Optional[str] = None
    """Filter exploitants by sexe (masculin/feminin)."""
    nature_exploitant_id: Optional[int] = None
    """Filter exploitants by nature_exploitant.id."""

    # Recensement
    status_id: Optional[int] = None
    """Filter recensements by status_id."""
    recenseur_id: Optional[int] = None
    """Filter recensements by recenseur_id (user who conducted the survey)."""

    class Config:
        # Allow .copy() with field overrides (Pydantic v1 style, compatible with v2)
        populate_by_name = True


# ══════════════════════════════════════════════════════════════════════════════
# FASTAPI DEPENDENCY
# ══════════════════════════════════════════════════════════════════════════════


def get_filters(
    campagne_id: Optional[int] = Query(
        None,
        alias="campagne_id",
        description="Filtre par campagne de recensement / تصفية حسب حملة الإحصاء",
        ge=1,
    ),
    wilaya_id: Optional[int] = Query(
        None,
        alias="wilaya_id",
        description="Filtre par wilaya / تصفية حسب الولاية",
        ge=1,
    ),
    commune_id: Optional[int] = Query(
        None,
        alias="commune_id",
        description="Filtre par commune / تصفية حسب البلدية",
        ge=1,
    ),
) -> DashboardFilters:
    """
    FastAPI dependency that parses the three global filter query params.

    Inject with:  filters: DashboardFilters = Depends(get_filters)
    """
    return DashboardFilters(
        campagne_id=campagne_id,
        wilaya_id=wilaya_id,
        commune_id=commune_id,
    )


# ══════════════════════════════════════════════════════════════════════════════
# WHERE CLAUSE BUILDER
# ══════════════════════════════════════════════════════════════════════════════


def build_where(filters: DashboardFilters) -> tuple[str, dict]:
    """
    Build a SQL WHERE clause string and a params dict from DashboardFilters.

    Always call with a copy of filters to prevent accidental mutation:
        where, params = build_where(filters.copy())

    Assumes the query already has these aliases in scope:
        r  → recensements
        e  → exploitations
        co → communes
        w  → wilayas (available if needed)

    Returns:
        (where_clause, params)
        where_clause  → e.g. "WHERE r.campagne_id = :campagne_id AND co.wilaya_id = :wilaya_id"
                         or   ""  (empty string when no filters are active)
        params        → dict of named parameters for SQLAlchemy text()

    Example:
        where, params = build_where(filters.copy())
        sql = f\"\"\"
            SELECT w.nom_fr, COUNT(e.id) AS total
            FROM exploitations e
            JOIN communes      co ON e.commune_id      = co.id
            JOIN wilayas       w  ON co.wilaya_id       = w.id
            JOIN recensements  r  ON r.exploitation_id  = e.id
            {where}
            GROUP BY w.nom_fr, w.nom_ar
            ORDER BY total DESC
            LIMIT 15
        \"\"\"
        result = db.execute(text(sql), params)
    """
    conditions: list[str] = []
    params: dict = {}

    if filters.campagne_id is not None:
        conditions.append("r.campagne_id = :campagne_id")
        params["campagne_id"] = filters.campagne_id

    if filters.wilaya_id is not None:
        conditions.append("co.wilaya_id = :wilaya_id")
        params["wilaya_id"] = filters.wilaya_id

    if filters.commune_id is not None:
        conditions.append("e.commune_id = :commune_id")
        params["commune_id"] = filters.commune_id

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    return where, params


# ══════════════════════════════════════════════════════════════════════════════
# CONVENIENCE: build WHERE appending extra conditions (for local filters)
# ══════════════════════════════════════════════════════════════════════════════


def build_where_extra(
    filters: DashboardFilters,
    extra_conditions: list[str],
    extra_params: dict,
) -> tuple[str, dict]:
    """
    Like build_where() but merges additional service-level conditions.

    Used when a service needs a local filter on top of the global ones.
    Example (culture category filter):

        where, params = build_where_extra(
            filters.copy(),
            extra_conditions=["tc.categorie_id = :cat_id"],
            extra_params={"cat_id": categorie_id},
        )

    Args:
        filters           → Global DashboardFilters (pass .copy())
        extra_conditions  → Additional raw SQL condition strings
        extra_params      → Additional named params to merge

    Returns:
        (where_clause, merged_params)
    """
    where, params = build_where(filters)

    if extra_conditions:
        if where:
            # Already have a WHERE — append with AND
            where = where + " AND " + " AND ".join(extra_conditions)
        else:
            where = "WHERE " + " AND ".join(extra_conditions)
        params.update(extra_params)

    return where, params
