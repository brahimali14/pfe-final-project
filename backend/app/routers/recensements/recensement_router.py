import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.config.database import get_db
from app.core.rbac import is_privileged
from app.core.territory import ScopeType, get_territory_scope
from app.dependencies.auth import get_current_user
from app.dependencies.rate_limit import recensement_submit_limiter
from app.models.auth.users import User
from app.schemas.recensements.recensement_schema import (
    Recensement,
    RecensementCreate,
    RecensementUpdate,
)
from app.services.recensements.recensement_service import RecensementService

router = APIRouter(prefix="", tags=["recensements"])
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# H-7: Territory validation helper
# ---------------------------------------------------------------------------

def _validate_recensement_territory(
    db: Session,
    current_user: User,
    campagne_id: int,
    exploitation_id: int,
) -> None:
    """H-7: Verify that current_user can create a recensement for the given
    campaign and exploitation based on their territory assignment.

    Rules:
    - Admin / Supervisor (national scope) → always allowed.
    - Wilaya-scoped user: campaign must be national or include their wilaya;
      exploitation's commune must belong to one of their wilayas.
    - Commune-scoped user: campaign must be national or include their parent
      wilaya; exploitation must be in one of their communes.

    Raises HTTPException 403 on territory violation.
    Raises HTTPException 404 if exploitation does not exist.
    """
    from app.models.exploitations.exploitations import Exploitation  # noqa: PLC0415
    from app.models.references.commune import Commune  # noqa: PLC0415
    from app.models.territory.campagne_territory import CampagneTerritory  # noqa: PLC0415

    scope = get_territory_scope(db, current_user)

    # National scope (admin / supervisor) — no restriction
    if scope is None or scope.is_national:
        return

    # ── Resolve effective wilaya IDs ──────────────────────────────────────
    # For commune-scoped users we expand their communes to parent wilayas
    # so that both campaign and exploitation checks use the same unit.
    effective_wilaya_ids: set[int] = set(scope.wilaya_ids)
    if scope.scope_type == ScopeType.COMMUNE and scope.commune_ids:
        parent_rows = (
            db.query(Commune.wilaya_id)
            .filter(Commune.id.in_(scope.commune_ids))
            .distinct()
            .all()
        )
        effective_wilaya_ids = {row[0] for row in parent_rows}

    # ── 1. Campaign territory check ───────────────────────────────────────
    ct_rows = (
        db.query(CampagneTerritory.wilaya_id)
        .filter(CampagneTerritory.campagne_id == campagne_id)
        .all()
    )
    if ct_rows:
        # Territorial campaign: at least one matching wilaya required
        ct_wilaya_ids = {row[0] for row in ct_rows}
        if not ct_wilaya_ids.intersection(effective_wilaya_ids):
            logger.warning(
                "H-7: user %s territory %s blocked from campaign %s (campaign wilayas=%s)",
                current_user.id, effective_wilaya_ids, campagne_id, ct_wilaya_ids,
            )
            raise HTTPException(
                status_code=403,
                detail={
                    "code": "CAMPAIGN_OUT_OF_TERRITORY",
                    "message": (
                        "Cette campagne n'est pas accessible depuis votre territoire. "
                        "/ هذه الحملة غير متاحة من منطقتك."
                    ),
                },
            )
    # National campaign (no CampagneTerritory rows) → accessible to everyone

    # ── 2. Exploitation territory check ──────────────────────────────────
    exploitation = (
        db.query(Exploitation)
        .filter(Exploitation.id == exploitation_id)
        .first()
    )
    if exploitation is None:
        raise HTTPException(status_code=404, detail="Exploitation not found")

    if scope.scope_type == ScopeType.COMMUNE:
        # Strict commune check
        if exploitation.commune_id not in set(scope.commune_ids):
            logger.warning(
                "H-7: user %s commune-scope %s blocked from exploitation %s (commune=%s)",
                current_user.id, scope.commune_ids, exploitation_id, exploitation.commune_id,
            )
            raise HTTPException(
                status_code=403,
                detail={
                    "code": "EXPLOITATION_OUT_OF_TERRITORY",
                    "message": (
                        "Cette exploitation n'est pas dans votre territoire assigné. "
                        "/ هذا المستثمر ليس ضمن منطقتك المعينة."
                    ),
                },
            )
    else:
        # Wilaya check via commune's parent wilaya
        commune = (
            db.query(Commune)
            .filter(Commune.id == exploitation.commune_id)
            .first()
        )
        if commune is None or commune.wilaya_id not in effective_wilaya_ids:
            logger.warning(
                "H-7: user %s wilaya-scope %s blocked from exploitation %s (wilaya=%s)",
                current_user.id, effective_wilaya_ids, exploitation_id,
                commune.wilaya_id if commune else None,
            )
            raise HTTPException(
                status_code=403,
                detail={
                    "code": "EXPLOITATION_OUT_OF_TERRITORY",
                    "message": (
                        "Cette exploitation n'est pas dans votre territoire assigné. "
                        "/ هذا المستثمر ليس ضمن منطقتك المعينة."
                    ),
                },
            )


# ---------------------------------------------------------------------------
# Recensements — ownership-scoped
# ---------------------------------------------------------------------------

@router.get("/recensements/", response_model=List[Recensement])
def get_recensements(
    skip: int = 0,
    limit: int = 100,
    campagne_id: Optional[int] = None,
    status_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"GET get_recensements skip={skip} limit={limit} campagne_id={campagne_id}")
    privileged = is_privileged(db, current_user)
    scope = get_territory_scope(db, current_user)
    return RecensementService.get_recensements(
        db,
        skip=skip,
        limit=limit,
        campagne_id=campagne_id,
        status_id=status_id,
        owner_user_id=current_user.id,
        is_privileged=privileged,
        territory_scope=scope,
    )


@router.get("/recensements/{recensement_id}", response_model=Recensement)
def get_recensement(
    recensement_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"GET get_recensement id={recensement_id}")
    privileged = is_privileged(db, current_user)
    recensement = RecensementService.get_recensement_by_id(
        db,
        recensement_id,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )
    if not recensement:
        raise HTTPException(status_code=404, detail="Recensement not found")
    return recensement


@router.post("/recensements/", response_model=Recensement)
def create_recensement(
    recensement: RecensementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _=Depends(recensement_submit_limiter),
):
    logger.info("POST create_recensement")
    # H-7: Verify agent's territory covers both the campaign and the exploitation
    _validate_recensement_territory(
        db, current_user, recensement.campagne_id, recensement.exploitation_id
    )
    return RecensementService.create_recensement(db, recensement, owner_user_id=current_user.id)


@router.put("/recensements/{recensement_id}", response_model=Recensement)
def update_recensement(
    recensement_id: int,
    recensement_update: RecensementUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"PUT update_recensement id={recensement_id}")
    privileged = is_privileged(db, current_user)

    # H-7: If campagne_id or exploitation_id is being changed, re-validate territory
    if not privileged and (
        recensement_update.campagne_id is not None
        or recensement_update.exploitation_id is not None
    ):
        # Resolve the final campagne/exploitation values after the update
        from app.models.recensements.recensement import Recensement as RecensementModel  # noqa: PLC0415
        existing = db.query(RecensementModel).filter(
            RecensementModel.id == recensement_id
        ).first()
        if existing:
            final_campagne_id = recensement_update.campagne_id or existing.campagne_id
            final_exploitation_id = recensement_update.exploitation_id or existing.exploitation_id
            _validate_recensement_territory(
                db, current_user, final_campagne_id, final_exploitation_id
            )

    recensement = RecensementService.update_recensement(
        db,
        recensement_id,
        recensement_update,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )
    if not recensement:
        raise HTTPException(status_code=404, detail="Recensement not found")
    return recensement


@router.delete("/recensements/{recensement_id}")
def delete_recensement(
    recensement_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"DELETE delete_recensement id={recensement_id}")
    privileged = is_privileged(db, current_user)
    deleted = RecensementService.delete_recensement(
        db,
        recensement_id,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )
    if not deleted:
        raise HTTPException(status_code=404, detail="Recensement not found")
    return {"message": "Recensement deleted"}
