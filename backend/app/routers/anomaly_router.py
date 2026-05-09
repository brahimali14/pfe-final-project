import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.rbac import PRIVILEGED_ROLES
from app.dependencies.auth import require_roles
from app.schemas.data_anomaly import DataAnomalyRead, DataAnomalyReviewUpdate
from app.services.anomaly_service import AnomalyService

router = APIRouter(
    prefix="/anomalies",
    tags=["anomalies"],
    dependencies=[Depends(require_roles(*PRIVILEGED_ROLES))],
)
logger = logging.getLogger(__name__)


@router.get("", response_model=list[DataAnomalyRead])
def get_anomalies(
    skip: int = 0,
    limit: int = 200,
    exploitation_id: int | None = None,
    anomaly_type: str | None = None,
    severity: str | None = None,
    supervisor_reviewed: bool | None = None,
    db: Session = Depends(get_db),
):
    logger.info("GET anomalies")
    return AnomalyService.get_anomalies(
        db=db,
        skip=skip,
        limit=limit,
        exploitation_id=exploitation_id,
        anomaly_type=anomaly_type,
        severity=severity,
        supervisor_reviewed=supervisor_reviewed,
    )


@router.get("/exploitation/{exploitation_id}", response_model=list[DataAnomalyRead])
def get_anomalies_for_exploitation(
    exploitation_id: int,
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
):
    logger.info("GET anomalies for exploitation_id=%s", exploitation_id)
    return AnomalyService.get_anomalies_for_exploitation(
        db=db,
        exploitation_id=exploitation_id,
        skip=skip,
        limit=limit,
    )


@router.post("/{anomaly_id}/review", response_model=DataAnomalyRead)
def review_anomaly(
    anomaly_id: int,
    payload: DataAnomalyReviewUpdate | None = None,
    db: Session = Depends(get_db),
):
    logger.info("POST review anomaly id=%s", anomaly_id)
    reviewed = True if payload is None else payload.supervisor_reviewed
    anomaly = AnomalyService.mark_reviewed(
        db=db,
        anomaly_id=anomaly_id,
        supervisor_reviewed=reviewed,
    )
    if anomaly is None:
        raise HTTPException(status_code=404, detail="Anomaly not found")
    return anomaly
