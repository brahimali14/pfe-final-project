"""Admin endpoints for territorial RBAC management.

All routes are protected by require_roles(RoleEnum.ADMIN).

Prefix: /api/auth/users/{user_id}/territories
        /api/auth/users/{user_id}/permissions
        /api/auth/campaigns/{campaign_id}/territories
"""

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.rbac import RoleEnum
from app.core.territory import get_user_permissions
from app.dependencies.auth import require_roles
from app.models.auth.users import User
from app.models.territory.campagne_territory import CampagneTerritory
from app.models.territory.user_permission import UserPermission
from app.models.territory.user_territory import UserTerritory
from app.schemas.territory import (
    CampagneTerritoryCreate,
    CampagneTerritoryResponse,
    TerritoryCreate,
    TerritoryResponse,
    UserPermissionsResponse,
    UserPermissionsUpdate,
)

router = APIRouter(tags=["territory-admin"])
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _get_user_or_404(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ---------------------------------------------------------------------------
# User territories
# ---------------------------------------------------------------------------


@router.get(
    "/users/{user_id}/territories",
    response_model=List[TerritoryResponse],
)
def list_user_territories(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """List all territory assignments for a user. Admin only."""
    _get_user_or_404(db, user_id)
    territories = (
        db.query(UserTerritory).filter(UserTerritory.user_id == user_id).all()
    )
    return territories


@router.post(
    "/users/{user_id}/territories",
    response_model=TerritoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_user_territory(
    user_id: int,
    payload: TerritoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """Assign a wilaya or commune territory to a user. Admin only."""
    _get_user_or_404(db, user_id)

    territory = UserTerritory(
        user_id=user_id,
        scope_type=payload.scope_type,
        wilaya_id=payload.wilaya_id,
        commune_id=payload.commune_id,
    )
    db.add(territory)
    db.commit()
    db.refresh(territory)
    logger.info(
        "territory_assigned user_id=%s scope=%s wilaya=%s commune=%s",
        user_id,
        payload.scope_type,
        payload.wilaya_id,
        payload.commune_id,
    )
    return territory


@router.delete(
    "/users/{user_id}/territories/{territory_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_user_territory(
    user_id: int,
    territory_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """Remove a territory assignment from a user. Admin only."""
    territory = (
        db.query(UserTerritory)
        .filter(UserTerritory.id == territory_id, UserTerritory.user_id == user_id)
        .first()
    )
    if territory is None:
        raise HTTPException(status_code=404, detail="Territory assignment not found")
    db.delete(territory)
    db.commit()
    logger.info("territory_removed id=%s user_id=%s", territory_id, user_id)


# ---------------------------------------------------------------------------
# User permissions
# ---------------------------------------------------------------------------


@router.get(
    "/users/{user_id}/permissions",
    response_model=UserPermissionsResponse,
)
def get_user_permissions_endpoint(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """Get dynamic permissions for a user. Admin only."""
    _get_user_or_404(db, user_id)
    perms = db.query(UserPermission).filter(UserPermission.user_id == user_id).first()
    if perms is None:
        # Return defaults (all false / null) without persisting
        return UserPermissionsResponse(
            user_id=user_id,
            can_export=False,
            can_view_statistics=False,
            max_dossiers_per_day=None,
            campaign_ids=None,
        )
    return perms


@router.put(
    "/users/{user_id}/permissions",
    response_model=UserPermissionsResponse,
)
def update_user_permissions(
    user_id: int,
    payload: UserPermissionsUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """Create or update dynamic permissions for a user. Admin only.

    Permissions are ADDITIVE — they never change the user's role.
    """
    _get_user_or_404(db, user_id)
    perms = db.query(UserPermission).filter(UserPermission.user_id == user_id).first()
    if perms is None:
        perms = UserPermission(user_id=user_id)
        db.add(perms)

    perms.can_export = payload.can_export
    perms.can_view_statistics = payload.can_view_statistics
    perms.max_dossiers_per_day = payload.max_dossiers_per_day
    perms.campaign_ids = payload.campaign_ids

    db.commit()
    db.refresh(perms)
    logger.info(
        "permissions_updated user_id=%s can_export=%s can_view_statistics=%s",
        user_id,
        perms.can_export,
        perms.can_view_statistics,
    )
    return perms


# ---------------------------------------------------------------------------
# Campaign territories
# ---------------------------------------------------------------------------


@router.get(
    "/campaigns/{campaign_id}/territories",
    response_model=List[CampagneTerritoryResponse],
)
def list_campaign_territories(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """List wilaya restrictions for a campaign.
    Empty list = national campaign (no restriction).
    Admin only.
    """
    territories = (
        db.query(CampagneTerritory)
        .filter(CampagneTerritory.campagne_id == campaign_id)
        .all()
    )
    return territories


@router.post(
    "/campaigns/{campaign_id}/territories",
    response_model=CampagneTerritoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_campaign_territory(
    campaign_id: int,
    payload: CampagneTerritoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """Restrict a campaign to a specific wilaya. Admin only."""
    entry = CampagneTerritory(campagne_id=campaign_id, wilaya_id=payload.wilaya_id)
    db.add(entry)
    try:
        db.commit()
        db.refresh(entry)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Territory already assigned to this campaign or invalid wilaya.",
        ) from exc
    return entry


@router.delete(
    "/campaigns/{campaign_id}/territories/{territory_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_campaign_territory(
    campaign_id: int,
    territory_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """Remove a wilaya restriction from a campaign. Admin only."""
    entry = (
        db.query(CampagneTerritory)
        .filter(
            CampagneTerritory.id == territory_id,
            CampagneTerritory.campagne_id == campaign_id,
        )
        .first()
    )
    if entry is None:
        raise HTTPException(
            status_code=404, detail="Campaign territory assignment not found"
        )
    db.delete(entry)
    db.commit()
