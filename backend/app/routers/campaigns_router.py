import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.rbac import is_privileged, is_campaign_manager, is_admin
from app.core.territory import get_territory_scope
from app.dependencies.auth import get_current_user
from app.dependencies.rate_limit import campaign_stats_limiter
from app.models.auth.users import User
from app.models.recensements.recensement import Recensement, RecensementCampagne
from app.models.references.wilaya import Wilaya
from app.models.territory.campagne_territory import CampagneTerritory
from app.schemas.campaigns import (
    RecensementCampagne as RecensementCampagneSchema,
    RecensementCampagneCreate,
    RecensementCampagneUpdate,
    RecensementCampagneStats,
    CampagneTerritoryResponse,
    CampagneTerritoryAdd,
)
from app.services.campaigns_service import CampaignsService

router = APIRouter(prefix="/campaigns", tags=["campaigns"])
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper — check campaign ownership for supervisors
# ---------------------------------------------------------------------------

def _require_campaign_manager(db: Session, user: User) -> bool:
    """Raise 403 if user is not a campaign manager (admin or supervisor)."""
    if not is_campaign_manager(db, user):
        raise HTTPException(
            status_code=403,
            detail="Seuls les administrateurs et superviseurs peuvent gérer les campagnes"
        )
    return is_admin(db, user)


def _check_campaign_ownership(campaign, user_id: int, admin: bool):
    """For supervisors, raise 403 if they don't own the campaign."""
    if not admin and campaign.created_by_user_id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Vous ne pouvez modifier que les campagnes que vous avez créées"
        )


def _check_national_campaign_conflict(db: Session, campaign_id: int) -> None:
    """H-6: A national campaign (no territories) cannot be activated if another is already active."""
    territory_count = db.query(CampagneTerritory).filter(
        CampagneTerritory.campagne_id == campaign_id
    ).count()
    if territory_count > 0:
        return  # Territorial campaign — multiple active are allowed

    # Campaigns with NO territory entries are considered national
    campaigns_with_territory = db.query(CampagneTerritory.campagne_id).subquery()
    active_national = (
        db.query(RecensementCampagne)
        .filter(
            RecensementCampagne.statut == "active",
            RecensementCampagne.id != campaign_id,
            ~RecensementCampagne.id.in_(campaigns_with_territory),
        )
        .count()
    )
    if active_national > 0:
        raise HTTPException(
            status_code=409,
            detail=(
                "Une campagne nationale est déjà active. "
                "Clôturez-la avant d'en activer une nouvelle, "
                "ou limitez la portée de cette campagne à des wilayas spécifiques."
            ),
        )


# ---------------------------------------------------------------------------
# Campaign endpoints
# ---------------------------------------------------------------------------

@router.get("/", response_model=List[RecensementCampagneSchema])
def list_campaigns(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List campaigns — all authenticated users, territory-filtered."""
    logger.info(f"GET campaigns skip={skip} limit={limit}")
    privileged = is_privileged(db, current_user)
    scope = get_territory_scope(db, current_user)
    return CampaignsService.get_campaigns(
        db,
        skip=skip,
        limit=limit,
        owner_user_id=current_user.id,
        is_privileged=privileged,
        territory_scope=scope,
    )


@router.get("/{campaign_id}", response_model=RecensementCampagneSchema)
def get_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get campaign by ID — visible to all authenticated users."""
    logger.info(f"GET campaign id={campaign_id}")
    campaign = CampaignsService.get_campaign(db, campaign_id=campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campagne non trouvée")
    return campaign


@router.get("/{campaign_id}/stats", response_model=RecensementCampagneStats)
def get_campaign_stats(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _=Depends(campaign_stats_limiter),
):
    """Get campaign statistics."""
    logger.info(f"GET campaign stats id={campaign_id}")
    privileged = is_privileged(db, current_user)
    try:
        return CampaignsService.get_campaign_stats(
            db,
            campaign_id=campaign_id,
            owner_user_id=current_user.id,
            is_privileged=privileged,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting campaign stats: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Erreur lors de la récupération des statistiques")


@router.post("/", response_model=RecensementCampagneSchema)
def create_campaign(
    campaign: RecensementCampagneCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create new campaign — ADMIN or SUPERVISOR only."""
    logger.info("POST create campaign")
    _require_campaign_manager(db, current_user)
    return CampaignsService.create_campaign(db=db, campaign=campaign, owner_user_id=current_user.id)


@router.put("/{campaign_id}", response_model=RecensementCampagneSchema)
def update_campaign(
    campaign_id: int,
    campaign_update: RecensementCampagneUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update campaign — ADMIN (any), SUPERVISOR (own only)."""
    logger.info(f"PUT campaign id={campaign_id}")
    admin = _require_campaign_manager(db, current_user)
    db_campaign = CampaignsService.get_campaign(db, campaign_id)
    if db_campaign is None:
        raise HTTPException(status_code=404, detail="Campagne non trouvée")
    _check_campaign_ownership(db_campaign, current_user.id, admin)

    updated = CampaignsService.update_campaign(
        db=db,
        campaign_id=campaign_id,
        campaign_update=campaign_update,
        owner_user_id=current_user.id,
        is_privileged=True,
    )
    return updated


@router.delete("/{campaign_id}")
def delete_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete campaign.
    - ADMIN: can delete any campaign, even with dossiers.
    - SUPERVISOR: can delete own campaigns only if they have 0 dossiers.
    """
    logger.info(f"DELETE campaign id={campaign_id}")
    admin = _require_campaign_manager(db, current_user)

    db_campaign = CampaignsService.get_campaign(db, campaign_id)
    if db_campaign is None:
        raise HTTPException(status_code=404, detail="Campagne non trouvée")
    _check_campaign_ownership(db_campaign, current_user.id, admin)

    # Supervisors cannot delete campaigns that have dossiers
    if not admin:
        dossier_count = db.query(Recensement).filter(
            Recensement.campagne_id == campaign_id
        ).count()
        if dossier_count > 0:
            raise HTTPException(
                status_code=403,
                detail=f"Impossible de supprimer: la campagne contient {dossier_count} dossier(s). "
                       "Seul un administrateur peut supprimer une campagne avec des dossiers."
            )

    CampaignsService.delete_campaign(
        db=db,
        campaign_id=campaign_id,
        owner_user_id=current_user.id,
        is_privileged=True,
    )
    return {"message": "Campagne supprimée avec succès"}


@router.post("/{campaign_id}/activate", response_model=RecensementCampagneSchema)
def activate_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Activate campaign — ADMIN (any), SUPERVISOR (own only).
    H-6: A national campaign cannot be activated if another national campaign is already active.
    Multiple territorial campaigns may be active simultaneously.
    """
    logger.info(f"POST activate campaign id={campaign_id}")
    admin = _require_campaign_manager(db, current_user)
    db_campaign = CampaignsService.get_campaign(db, campaign_id)
    if db_campaign is None:
        raise HTTPException(status_code=404, detail="Campagne non trouvée")
    _check_campaign_ownership(db_campaign, current_user.id, admin)

    # H-6: enforce single national active campaign rule
    _check_national_campaign_conflict(db, campaign_id)

    activated = CampaignsService.activate_campaign(
        db=db, campaign_id=campaign_id, owner_user_id=current_user.id, is_privileged=True
    )
    return activated


@router.post("/{campaign_id}/close", response_model=RecensementCampagneSchema)
def close_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Close campaign — ADMIN (any), SUPERVISOR (own only)."""
    logger.info(f"POST close campaign id={campaign_id}")
    admin = _require_campaign_manager(db, current_user)
    db_campaign = CampaignsService.get_campaign(db, campaign_id)
    if db_campaign is None:
        raise HTTPException(status_code=404, detail="Campagne non trouvée")
    _check_campaign_ownership(db_campaign, current_user.id, admin)

    closed = CampaignsService.close_campaign(
        db=db, campaign_id=campaign_id, owner_user_id=current_user.id, is_privileged=True
    )
    return closed


# ---------------------------------------------------------------------------
# Campaign territory endpoints
# ---------------------------------------------------------------------------

@router.get("/{campaign_id}/territories", response_model=List[CampagneTerritoryResponse])
def get_campaign_territories(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List wilayas assigned to a campaign (empty = national scope)."""
    logger.info(f"GET campaign territories campaign_id={campaign_id}")
    entries = (
        db.query(CampagneTerritory)
        .filter(CampagneTerritory.campagne_id == campaign_id)
        .all()
    )
    result = []
    for e in entries:
        wilaya = db.query(Wilaya).filter(Wilaya.id == e.wilaya_id).first()
        result.append(CampagneTerritoryResponse(
            id=e.id,
            campagne_id=e.campagne_id,
            wilaya_id=e.wilaya_id,
            wilaya_nom_fr=wilaya.nom_fr if wilaya else None,
            wilaya_nom_ar=wilaya.nom_ar if wilaya else None,
        ))
    return result


@router.post("/{campaign_id}/territories", response_model=CampagneTerritoryResponse)
def add_campaign_territory(
    campaign_id: int,
    payload: CampagneTerritoryAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Assign a wilaya to a campaign — ADMIN (any), SUPERVISOR (own only)."""
    logger.info(f"POST campaign territory campaign_id={campaign_id} wilaya_id={payload.wilaya_id}")
    admin = _require_campaign_manager(db, current_user)
    db_campaign = CampaignsService.get_campaign(db, campaign_id)
    if db_campaign is None:
        raise HTTPException(status_code=404, detail="Campagne non trouvée")
    _check_campaign_ownership(db_campaign, current_user.id, admin)

    wilaya = db.query(Wilaya).filter(Wilaya.id == payload.wilaya_id).first()
    if not wilaya:
        raise HTTPException(status_code=404, detail="Wilaya non trouvée")

    existing = db.query(CampagneTerritory).filter(
        CampagneTerritory.campagne_id == campaign_id,
        CampagneTerritory.wilaya_id == payload.wilaya_id,
    ).first()
    if existing:
        return CampagneTerritoryResponse(
            id=existing.id, campagne_id=campaign_id, wilaya_id=payload.wilaya_id,
            wilaya_nom_fr=wilaya.nom_fr, wilaya_nom_ar=wilaya.nom_ar,
        )

    entry = CampagneTerritory(campagne_id=campaign_id, wilaya_id=payload.wilaya_id)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return CampagneTerritoryResponse(
        id=entry.id, campagne_id=campaign_id, wilaya_id=payload.wilaya_id,
        wilaya_nom_fr=wilaya.nom_fr, wilaya_nom_ar=wilaya.nom_ar,
    )


@router.delete("/{campaign_id}/territories/{wilaya_id}")
def remove_campaign_territory(
    campaign_id: int,
    wilaya_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove a wilaya from a campaign's scope — ADMIN (any), SUPERVISOR (own only)."""
    logger.info(f"DELETE campaign territory campaign_id={campaign_id} wilaya_id={wilaya_id}")
    admin = _require_campaign_manager(db, current_user)
    db_campaign = CampaignsService.get_campaign(db, campaign_id)
    if db_campaign is None:
        raise HTTPException(status_code=404, detail="Campagne non trouvée")
    _check_campaign_ownership(db_campaign, current_user.id, admin)

    entry = db.query(CampagneTerritory).filter(
        CampagneTerritory.campagne_id == campaign_id,
        CampagneTerritory.wilaya_id == wilaya_id,
    ).first()
    if entry:
        db.delete(entry)
        db.commit()
    return {"message": "Territoire retiré"}
