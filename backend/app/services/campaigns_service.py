import logging
from typing import TYPE_CHECKING, List, Optional

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.recensements.recensement import RecensementCampagne, Recensement
from app.schemas.campaigns import (
    RecensementCampagneCreate,
    RecensementCampagneUpdate,
)
from app.services.audit_service import AuditService

if TYPE_CHECKING:
    from app.core.territory import TerritoryScope

logger = logging.getLogger(__name__)


class CampaignsService:
    """Service for managing census campaigns"""

    @staticmethod
    def get_campaigns(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
        territory_scope: "TerritoryScope | None" = None,
    ) -> List[RecensementCampagne]:
        """Get list of campaigns — all authenticated users see all campaigns.
        Campaigns are shared reference data managed by admins/supervisors.
        Agents need to see all campaigns to select the active one for census work."""
        query = db.query(RecensementCampagne)

        if territory_scope is not None and not territory_scope.is_national:
            from app.utils.territory_filter import apply_territory_filter  # noqa: PLC0415

            query = apply_territory_filter(db, query, territory_scope, "campaign")

        return query.order_by(RecensementCampagne.annee.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_campaign(
        db: Session,
        campaign_id: int,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> Optional[RecensementCampagne]:
        """Get single campaign by ID — visible to all authenticated users."""
        query = db.query(RecensementCampagne).filter(RecensementCampagne.id == campaign_id)
        
        return query.first()

    @staticmethod
    def create_campaign(
        db: Session,
        campaign: RecensementCampagneCreate,
        owner_user_id: int,
    ) -> RecensementCampagne:
        """Create new campaign"""
        try:
            db_campaign = RecensementCampagne(
                **campaign.model_dump(),
                created_by_user_id=owner_user_id,
            )
            db.add(db_campaign)
            db.flush()
            AuditService.log_mutation(
                db=db,
                entity_type="campaign",
                entity_id=db_campaign.id,
                action="create",
                user_id=owner_user_id,
                before_data=None,
                after_data=AuditService.model_to_dict(db_campaign),
            )
            db.commit()
            db.refresh(db_campaign)
            logger.info(f"Campaign created: id={db_campaign.id}, year={db_campaign.annee}")
            return db_campaign
        except IntegrityError as exc:
            db.rollback()
            logger.warning(f"Campaign creation failed: {str(exc)}")
            raise HTTPException(
                status_code=400,
                detail="Une campagne avec cette année existe déjà"
            ) from exc
        except Exception as exc:
            db.rollback()
            logger.error(f"Error creating campaign: {str(exc)}", exc_info=True)
            raise

    @staticmethod
    def update_campaign(
        db: Session,
        campaign_id: int,
        campaign_update: RecensementCampagneUpdate,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> Optional[RecensementCampagne]:
        """Update campaign"""
        db_campaign = CampaignsService.get_campaign(
            db, campaign_id, owner_user_id, is_privileged
        )
        if db_campaign is None:
            return None

        try:
            update_data = campaign_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_campaign, field, value)
            
            db_campaign.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(db_campaign)
            logger.info(f"Campaign updated: id={campaign_id}")
            return db_campaign
        except Exception as exc:
            db.rollback()
            logger.error(f"Error updating campaign {campaign_id}: {str(exc)}", exc_info=True)
            raise

    @staticmethod
    def delete_campaign(
        db: Session,
        campaign_id: int,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> bool:
        """Delete campaign"""
        db_campaign = CampaignsService.get_campaign(
            db, campaign_id, owner_user_id, is_privileged
        )
        if db_campaign is None:
            return False

        try:
            before_data = AuditService.model_to_dict(db_campaign)
            db.delete(db_campaign)
            AuditService.log_mutation(
                db=db,
                entity_type="campaign",
                entity_id=campaign_id,
                action="delete",
                user_id=owner_user_id,
                before_data=before_data,
                after_data=None,
            )
            db.commit()
            logger.info(f"Campaign deleted: id={campaign_id}")
            return True
        except Exception as exc:
            db.rollback()
            logger.error(f"Error deleting campaign {campaign_id}: {str(exc)}", exc_info=True)
            raise

    @staticmethod
    def activate_campaign(
        db: Session,
        campaign_id: int,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> Optional[RecensementCampagne]:
        """Activate campaign (change status to 'active')"""
        db_campaign = CampaignsService.get_campaign(
            db, campaign_id, owner_user_id, is_privileged
        )
        if db_campaign is None:
            return None

        try:
            before_data = AuditService.model_to_dict(db_campaign)
            db_campaign.statut = "active"
            db_campaign.updated_at = datetime.utcnow()
            AuditService.log_mutation(
                db=db,
                entity_type="campaign",
                entity_id=campaign_id,
                action="activate",
                user_id=owner_user_id,
                before_data=before_data,
                after_data=AuditService.model_to_dict(db_campaign),
            )
            db.commit()
            db.refresh(db_campaign)
            logger.info(f"Campaign activated: id={campaign_id}")
            return db_campaign
        except Exception as exc:
            db.rollback()
            logger.error(f"Error activating campaign {campaign_id}: {str(exc)}", exc_info=True)
            raise

    @staticmethod
    def close_campaign(
        db: Session,
        campaign_id: int,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> Optional[RecensementCampagne]:
        """Close campaign (change status to 'clotured')"""
        db_campaign = CampaignsService.get_campaign(
            db, campaign_id, owner_user_id, is_privileged
        )
        if db_campaign is None:
            return None

        try:
            before_data = AuditService.model_to_dict(db_campaign)
            db_campaign.statut = "clotured"
            db_campaign.updated_at = datetime.utcnow()
            AuditService.log_mutation(
                db=db,
                entity_type="campaign",
                entity_id=campaign_id,
                action="close",
                user_id=owner_user_id,
                before_data=before_data,
                after_data=AuditService.model_to_dict(db_campaign),
            )
            db.commit()
            db.refresh(db_campaign)
            logger.info(f"Campaign closed: id={campaign_id}")
            return db_campaign
        except Exception as exc:
            db.rollback()
            logger.error(f"Error closing campaign {campaign_id}: {str(exc)}", exc_info=True)
            raise

    @staticmethod
    def get_campaign_stats(
        db: Session,
        campaign_id: int,
        owner_user_id: Optional[int] = None,
        is_privileged: bool = False,
    ) -> dict:
        """Get campaign statistics"""
        db_campaign = CampaignsService.get_campaign(
            db, campaign_id, owner_user_id, is_privileged
        )
        if db_campaign is None:
            raise HTTPException(status_code=404, detail="Campaign not found")

        # Get stats from recensements
        try:
            total_dossiers = db.query(Recensement).filter(
                Recensement.campagne_id == campaign_id
            ).count()
            
            dossiers_en_cours = db.query(Recensement).filter(
                Recensement.campagne_id == campaign_id,
                Recensement.status_id.in_([1, 2, 3])  # En cours(1), Recensé(2), Contrôlé(3)
            ).count()
            
            dossiers_valides = db.query(Recensement).filter(
                Recensement.campagne_id == campaign_id,
                Recensement.status_id == 4  # Validé(4)
            ).count()
        except Exception as e:
            logger.error(f"Error querying recensements for campaign {campaign_id}: {str(e)}", exc_info=True)
            # Return defaults if query fails
            total_dossiers = 0
            dossiers_en_cours = 0
            dossiers_valides = 0
        
        taux_progression = (
            (dossiers_valides / total_dossiers * 100) if total_dossiers > 0 else 0
        )

        return {
            "id": db_campaign.id,
            "nom_fr": db_campaign.nom_fr,
            "nom_ar": db_campaign.nom_ar,
            "annee": db_campaign.annee,
            "date_debut": db_campaign.date_debut,
            "date_fin": db_campaign.date_fin,
            "description_fr": db_campaign.description_fr,
            "description_ar": db_campaign.description_ar,
            "statut": db_campaign.statut,
            "total_dossiers": total_dossiers,
            "dossiers_en_cours": dossiers_en_cours,
            "dossiers_valides": dossiers_valides,
            "taux_progression": round(taux_progression, 2),
        }
