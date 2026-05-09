import logging
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.data_anomaly import DataAnomaly
from app.models.exploitations.blocks import Block
from app.models.exploitations.exploitations import Exploitation
from app.models.recensements.cheptel import Apiculture, Aviculture, Bovin, Cheptel
from app.models.recensements.eau import Irrigation
from app.models.recensements.recensement import Recensement
from app.models.recensements.superficie import Superficie

logger = logging.getLogger(__name__)


class AnomalyService:
    DETECTOR_NAME = "system.rule-engine"

    MAX_TOTAL_CHEPTEL = 20000
    MAX_TOTAL_BOVINS = 5000
    MAX_TOTAL_AVICULTURE = 200000
    MAX_TOTAL_RUCHES = 30000

    @staticmethod
    def _to_float(value: Decimal | int | float | None) -> float:
        if value is None:
            return 0.0
        return float(value)

    @staticmethod
    def create_anomaly(
        db: Session,
        exploitation_id: int,
        anomaly_type: str,
        severity: str,
        message: str,
        detected_by: str,
    ) -> DataAnomaly:
        anomaly = DataAnomaly(
            exploitation_id=int(exploitation_id),
            anomaly_type=anomaly_type,
            severity=severity,
            message=message,
            detected_by=detected_by,
            supervisor_reviewed=False,
        )
        db.add(anomaly)
        return anomaly

    @staticmethod
    def _clear_system_anomalies(db: Session, exploitation_id: int) -> None:
        db.query(DataAnomaly).filter(
            DataAnomaly.exploitation_id == int(exploitation_id),
            DataAnomaly.detected_by == AnomalyService.DETECTOR_NAME,
            DataAnomaly.supervisor_reviewed.is_(False),
        ).delete(synchronize_session=False)

    @staticmethod
    def _latest_recensement(db: Session, exploitation_id: int) -> Recensement | None:
        return (
            db.query(Recensement)
            .filter(Recensement.exploitation_id == int(exploitation_id))
            .order_by(Recensement.id.desc())
            .first()
        )

    @staticmethod
    def detect_anomalies(db: Session, exploitation_id: int) -> list[DataAnomaly]:
        exploitation_id = int(exploitation_id)
        created: list[DataAnomaly] = []

        AnomalyService._clear_system_anomalies(db, exploitation_id)

        exploitation = db.query(Exploitation).filter(Exploitation.id == exploitation_id).first()
        if exploitation is None:
            return created

        exploitation_surface = (
            AnomalyService._to_float(exploitation.superficie_batie)
            + AnomalyService._to_float(exploitation.superficie_non_batie)
        )

        # Rule 1: surface_outlier (sum block surfaces > exploitation surface)
        blocks_surface_sum = (
            db.query(func.coalesce(func.sum(Block.superficie), 0))
            .filter(Block.exploitation_id == exploitation_id)
            .scalar()
        )
        blocks_surface = AnomalyService._to_float(blocks_surface_sum)

        if exploitation_surface > 0 and blocks_surface > exploitation_surface + 0.01:
            created.append(
                AnomalyService.create_anomaly(
                    db=db,
                    exploitation_id=exploitation_id,
                    anomaly_type="surface_outlier",
                    severity="error",
                    message=(
                        f"Somme des superficies des blocks ({blocks_surface:.2f} ha) "
                        f"> superficie exploitation ({exploitation_surface:.2f} ha)."
                    ),
                    detected_by=AnomalyService.DETECTOR_NAME,
                )
            )

        latest_recensement = AnomalyService._latest_recensement(db, exploitation_id)
        if latest_recensement is None:
            return created

        recensement_id = int(latest_recensement.id)

        # Rule 2: livestock_implausible
        total_cheptel = AnomalyService._to_float(
            db.query(func.coalesce(func.sum(Cheptel.nombre_total), 0))
            .filter(Cheptel.recensement_id == recensement_id)
            .scalar()
        )
        total_bovins = AnomalyService._to_float(
            db.query(func.coalesce(func.sum(Bovin.nombre), 0))
            .filter(Bovin.recensement_id == recensement_id)
            .scalar()
        )
        total_aviculture = AnomalyService._to_float(
            db.query(func.coalesce(func.sum(func.coalesce(Aviculture.nb_ponte, 0) + func.coalesce(Aviculture.nb_chaire, 0)), 0))
            .filter(Aviculture.recensement_id == recensement_id)
            .scalar()
        )
        total_ruches = AnomalyService._to_float(
            db.query(func.coalesce(func.sum(Apiculture.nb_ruches_total), 0))
            .filter(Apiculture.recensement_id == recensement_id)
            .scalar()
        )

        livestock_flags: list[str] = []
        if total_cheptel > AnomalyService.MAX_TOTAL_CHEPTEL:
            livestock_flags.append(
                f"cheptel_total={int(total_cheptel)}>{AnomalyService.MAX_TOTAL_CHEPTEL}"
            )
        if total_bovins > AnomalyService.MAX_TOTAL_BOVINS:
            livestock_flags.append(
                f"bovins_total={int(total_bovins)}>{AnomalyService.MAX_TOTAL_BOVINS}"
            )
        if total_aviculture > AnomalyService.MAX_TOTAL_AVICULTURE:
            livestock_flags.append(
                f"aviculture_total={int(total_aviculture)}>{AnomalyService.MAX_TOTAL_AVICULTURE}"
            )
        if total_ruches > AnomalyService.MAX_TOTAL_RUCHES:
            livestock_flags.append(
                f"ruches_total={int(total_ruches)}>{AnomalyService.MAX_TOTAL_RUCHES}"
            )

        if livestock_flags:
            created.append(
                AnomalyService.create_anomaly(
                    db=db,
                    exploitation_id=exploitation_id,
                    anomaly_type="livestock_implausible",
                    severity="warning",
                    message="Comptages d'elevage plausibilite depassee: " + "; ".join(livestock_flags),
                    detected_by=AnomalyService.DETECTOR_NAME,
                )
            )

        # Rule 3: irrigation_inconsistent (irrigated surface > total surface)
        irrigation_surface = AnomalyService._to_float(
            db.query(func.coalesce(func.sum(Irrigation.surface), 0))
            .filter(Irrigation.recensement_id == recensement_id)
            .scalar()
        )
        recensement_total_surface = AnomalyService._to_float(
            db.query(
                func.coalesce(
                    func.sum(
                        func.coalesce(Superficie.surface_sec, 0)
                        + func.coalesce(Superficie.surface_irrigue, 0)
                    ),
                    0,
                )
            )
            .filter(Superficie.recensement_id == recensement_id)
            .scalar()
        )

        reference_surface = exploitation_surface if exploitation_surface > 0 else recensement_total_surface
        if reference_surface > 0 and irrigation_surface > reference_surface + 0.01:
            created.append(
                AnomalyService.create_anomaly(
                    db=db,
                    exploitation_id=exploitation_id,
                    anomaly_type="irrigation_inconsistent",
                    severity="error",
                    message=(
                        f"Superficie irriguee ({irrigation_surface:.2f} ha) "
                        f"> superficie totale ({reference_surface:.2f} ha)."
                    ),
                    detected_by=AnomalyService.DETECTOR_NAME,
                )
            )

        return created

    @staticmethod
    def get_anomalies(
        db: Session,
        skip: int = 0,
        limit: int = 200,
        exploitation_id: int | None = None,
        anomaly_type: str | None = None,
        severity: str | None = None,
        supervisor_reviewed: bool | None = None,
    ) -> list[DataAnomaly]:
        query = db.query(DataAnomaly)

        if exploitation_id is not None:
            query = query.filter(DataAnomaly.exploitation_id == int(exploitation_id))
        if anomaly_type:
            query = query.filter(DataAnomaly.anomaly_type == anomaly_type)
        if severity:
            query = query.filter(DataAnomaly.severity == severity)
        if supervisor_reviewed is not None:
            query = query.filter(DataAnomaly.supervisor_reviewed == supervisor_reviewed)

        skip = max(int(skip or 0), 0)
        limit = max(min(int(limit or 200), 1000), 1)

        return (
            query.order_by(DataAnomaly.created_at.desc(), DataAnomaly.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_anomalies_for_exploitation(
        db: Session,
        exploitation_id: int,
        skip: int = 0,
        limit: int = 200,
    ) -> list[DataAnomaly]:
        return AnomalyService.get_anomalies(
            db=db,
            skip=skip,
            limit=limit,
            exploitation_id=exploitation_id,
        )

    @staticmethod
    def mark_reviewed(db: Session, anomaly_id: int, supervisor_reviewed: bool = True) -> DataAnomaly | None:
        anomaly = db.query(DataAnomaly).filter(DataAnomaly.id == int(anomaly_id)).first()
        if anomaly is None:
            return None
        anomaly.supervisor_reviewed = bool(supervisor_reviewed)
        db.commit()
        db.refresh(anomaly)
        return anomaly
