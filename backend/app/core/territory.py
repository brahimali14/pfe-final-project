"""Territorial RBAC core module.

Two orthogonal dimensions govern data access:
  1. RBAC  → what actions can the user perform?
  2. Territory → on which geographic data?

This module handles dimension 2.

Scope hierarchy (most → least restrictive):
  commune < wilaya < national

Rules by role:
  ADMIN / SUPERVISOR  → always national (no territory filter)
  CONTROLEUR          → filtered to their assigned wilayas
  AGENT               → filtered to their assigned communes;
                        must have ≥1 territory or login is blocked (403)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, List, Optional

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class ScopeType(str, Enum):
    NATIONAL = "national"
    WILAYA = "wilaya"
    COMMUNE = "commune"


@dataclass
class TerritoryScope:
    """Resolved territory scope for a user.

    Attributes:
        scope_type: overall scope level
        wilaya_ids: wilayas the user can access (empty = unrestricted / national)
        commune_ids: communes the user can access (empty = unrestricted / national)
        is_national: True → no territorial filter applied
    """

    scope_type: ScopeType
    wilaya_ids: List[int] = field(default_factory=list)
    commune_ids: List[int] = field(default_factory=list)

    @property
    def is_national(self) -> bool:
        return self.scope_type == ScopeType.NATIONAL


def get_territory_scope(db: "Session", user) -> Optional[TerritoryScope]:
    """Return the territory scope for *user*.

    Returns:
        TerritoryScope  — the resolved scope
        None            — agent has no territory (must be blocked at login)
    """
    # Deferred imports to avoid circular dependency chains.
    from app.core.rbac import RoleEnum  # noqa: PLC0415
    from app.models.territory.user_territory import UserTerritory  # noqa: PLC0415
    from app.services.auth_service import AuthService  # noqa: PLC0415

    roles = {r.lower() for r in AuthService.get_user_roles(db, user.id)}

    # Admins and supervisors always see everything.
    if roles.intersection({RoleEnum.ADMIN, RoleEnum.SUPERVISOR}):
        return TerritoryScope(scope_type=ScopeType.NATIONAL)

    territories = (
        db.query(UserTerritory).filter(UserTerritory.user_id == user.id).all()
    )

    if not territories:
        if RoleEnum.AGENT in roles:
            # Signal that this agent must be blocked.
            logger.warning("territory_check: agent id=%s has no territory", user.id)
            return None
        # Controleur without territory → national (admin can assign later)
        logger.info(
            "territory_check: controleur id=%s has no territory → national", user.id
        )
        return TerritoryScope(scope_type=ScopeType.NATIONAL)

    wilaya_ids = [
        t.wilaya_id
        for t in territories
        if t.scope_type == ScopeType.WILAYA and t.wilaya_id is not None
    ]
    commune_ids = [
        t.commune_id
        for t in territories
        if t.scope_type == ScopeType.COMMUNE and t.commune_id is not None
    ]

    if commune_ids and not wilaya_ids:
        scope_type = ScopeType.COMMUNE
    elif wilaya_ids:
        scope_type = ScopeType.WILAYA
    else:
        scope_type = ScopeType.NATIONAL

    return TerritoryScope(
        scope_type=scope_type,
        wilaya_ids=wilaya_ids,
        commune_ids=commune_ids,
    )


def get_user_permissions(db: "Session", user) -> Optional[object]:
    """Return UserPermission row for *user*, or None if not set."""
    from app.models.territory.user_permission import UserPermission  # noqa: PLC0415

    return (
        db.query(UserPermission).filter(UserPermission.user_id == user.id).first()
    )
