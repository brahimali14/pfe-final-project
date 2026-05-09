"""Territory filter utilities.

Provides ``apply_territory_filter()`` which appends SQLAlchemy WHERE clauses
to an existing query based on the user's resolved TerritoryScope.

Supported entity types (pass via *entity* parameter):
  - "exploitation"   → filters on Exploitation.commune_id / Commune.wilaya_id
  - "exploitant"     → filters via Exploitation sub-join
  - "recensement"    → filters via Recensement → Exploitation chain
  - "campaign"       → filters via CampagneTerritory (NULL entries = national)

Filter logic:
  - NATIONAL scope → query returned unchanged
  - WILAYA scope   → filter by wilaya_ids (via commune subquery)
  - COMMUNE scope  → filter by commune_ids (direct)
  - Mixed          → OR between wilaya-derived communes and explicit commune_ids
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from sqlalchemy.orm import Query, Session

    from app.core.territory import TerritoryScope

logger = logging.getLogger(__name__)


def _commune_ids_for_wilayas(db: "Session", wilaya_ids: list[int]) -> "Query":
    """Return a subquery of commune IDs belonging to *wilaya_ids*."""
    from app.models.references.commune import Commune  # noqa: PLC0415

    return db.query(Commune.id).filter(Commune.wilaya_id.in_(wilaya_ids)).subquery()


def apply_territory_filter(
    db: "Session",
    query: "Query",
    scope: Optional["TerritoryScope"],
    entity: str,
) -> "Query":
    """Append territory WHERE clauses to *query*.

    Args:
        db:     active SQLAlchemy session (needed for subqueries)
        query:  the base query to augment
        scope:  resolved TerritoryScope for the current user;
                if None or national → query returned unchanged
        entity: one of "exploitation", "exploitant", "recensement", "campaign"

    Returns:
        Augmented query.
    """
    if scope is None or scope.is_national:
        return query

    entity_handlers = {
        "exploitation": _filter_exploitation,
        "exploitant": _filter_exploitant,
        "recensement": _filter_recensement,
        "campaign": _filter_campaign,
    }

    handler = entity_handlers.get(entity)
    if handler is None:
        logger.warning("apply_territory_filter: unknown entity '%s'", entity)
        return query

    return handler(db, query, scope)


# ---------------------------------------------------------------------------
# Entity-specific handlers
# ---------------------------------------------------------------------------


def _filter_exploitation(
    db: "Session", query: "Query", scope: "TerritoryScope"
) -> "Query":
    from sqlalchemy import or_  # noqa: PLC0415

    from app.models.exploitations.exploitations import Exploitation  # noqa: PLC0415

    conditions = []

    if scope.wilaya_ids:
        subq = _commune_ids_for_wilayas(db, scope.wilaya_ids)
        conditions.append(Exploitation.commune_id.in_(subq))

    if scope.commune_ids:
        conditions.append(Exploitation.commune_id.in_(scope.commune_ids))

    if conditions:
        query = query.filter(or_(*conditions))

    return query


def _filter_exploitant(
    db: "Session", query: "Query", scope: "TerritoryScope"
) -> "Query":
    """Filter exploitants that have at least one exploitation in scope."""
    from sqlalchemy import or_  # noqa: PLC0415

    from app.models.exploitations.exploitations import Exploitation  # noqa: PLC0415
    from app.models.exploitants import Exploitant  # noqa: PLC0415

    conditions = []

    if scope.wilaya_ids:
        subq = _commune_ids_for_wilayas(db, scope.wilaya_ids)
        conditions.append(
            db.query(Exploitation.exploitant_id)
            .filter(Exploitation.commune_id.in_(subq))
            .correlate(Exploitant)
            .exists()
            .correlate(Exploitant)
        )

    if scope.commune_ids:
        conditions.append(
            db.query(Exploitation.exploitant_id)
            .filter(
                Exploitation.exploitant_id == Exploitant.id,
                Exploitation.commune_id.in_(scope.commune_ids),
            )
            .exists()
        )

    if conditions:
        query = query.filter(or_(*conditions))

    return query


def _filter_recensement(
    db: "Session", query: "Query", scope: "TerritoryScope"
) -> "Query":
    from sqlalchemy import or_  # noqa: PLC0415

    from app.models.exploitations.exploitations import Exploitation  # noqa: PLC0415
    from app.models.recensements.recensement import Recensement  # noqa: PLC0415

    conditions = []

    if scope.wilaya_ids:
        subq = _commune_ids_for_wilayas(db, scope.wilaya_ids)
        exploitation_subq = (
            db.query(Exploitation.id)
            .filter(Exploitation.commune_id.in_(subq))
            .subquery()
        )
        conditions.append(Recensement.exploitation_id.in_(exploitation_subq))

    if scope.commune_ids:
        exploitation_subq = (
            db.query(Exploitation.id)
            .filter(Exploitation.commune_id.in_(scope.commune_ids))
            .subquery()
        )
        conditions.append(Recensement.exploitation_id.in_(exploitation_subq))

    if conditions:
        query = query.filter(or_(*conditions))

    return query


def _filter_campaign(
    db: "Session", query: "Query", scope: "TerritoryScope"
) -> "Query":
    """Show campaigns that are national (no CampagneTerritory entries) OR
    that have at least one entry matching the user's wilaya scope.

    For commune-scope users, visibility is based on their communes' wilayas.
    """
    from sqlalchemy import or_  # noqa: PLC0415

    from app.models.recensements.recensement import (  # noqa: PLC0415
        RecensementCampagne,
    )
    from app.models.territory.campagne_territory import (  # noqa: PLC0415
        CampagneTerritory,
    )

    # Determine effective wilaya IDs for this scope
    effective_wilaya_ids: list[int] = list(scope.wilaya_ids)

    if scope.commune_ids and not scope.wilaya_ids:
        # Expand commune_ids → wilaya_ids via subquery
        from app.models.references.commune import Commune  # noqa: PLC0415

        parent_wilayas = (
            db.query(Commune.wilaya_id)
            .filter(Commune.id.in_(scope.commune_ids))
            .distinct()
            .all()
        )
        effective_wilaya_ids = [row[0] for row in parent_wilayas]

    # National campaigns: no CampagneTerritory rows
    national_subq = (
        ~db.query(CampagneTerritory)
        .filter(CampagneTerritory.campagne_id == RecensementCampagne.id)
        .exists()
    )

    # Territorial campaigns matching user's wilayas
    if effective_wilaya_ids:
        territorial_subq = (
            db.query(CampagneTerritory)
            .filter(
                CampagneTerritory.campagne_id == RecensementCampagne.id,
                CampagneTerritory.wilaya_id.in_(effective_wilaya_ids),
            )
            .exists()
        )
        query = query.filter(or_(national_subq, territorial_subq))
    else:
        # No effective wilayas → show only national campaigns
        query = query.filter(national_subq)

    return query
