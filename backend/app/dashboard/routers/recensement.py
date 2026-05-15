"""
routers/recensement.py — Group 9 (AgriDash)
GET /api/v1/dashboard/recensement/*

Endpoints:
    GET /kpis           → KpiResponse   (5 KPI cards)
    GET /pipeline       → ChartResponse (stacked bar — % by status across full width)
    GET /statuts        → ChartResponse (pie — overall status distribution)
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.config.database import get_db
from app.dashboard.filters import DashboardFilters, get_filters
from app.dashboard.schemas import ChartResponse, KpiResponse
from app.dashboard.services import recensement_service as svc

router = APIRouter(
    prefix="/recensement",
    tags=["Dashboard - Recensement / الإحصاء"],
)


@router.get("/kpis", response_model=KpiResponse)
def get_kpis(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """
    5 KPIs:
      - Total recensements
      - % validés              (alert < 80%)
      - % en attente contrôle  (alert > 20% — reversed)
      - % rejetés              (alert > 5%  — reversed)
      - Nbre agents recenseurs
    """
    return svc.get_kpis(db, filters)


@router.get("/pipeline", response_model=ChartResponse)
def pipeline(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """
    Stacked horizontal bar — single bar showing % breakdown across all 5 statuses:
    En cours | Recensé | Contrôlé | Validé | Rejeté
    Uses data= for all 5 values; labels=status names.
    """
    return svc.get_pipeline(db, filters)





@router.get("/statuts", response_model=ChartResponse)
def statuts(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Pie — overall count per recensement status (En cours/Recensé/Contrôlé/Validé/Rejeté)."""
    return svc.get_statuts(db, filters)
