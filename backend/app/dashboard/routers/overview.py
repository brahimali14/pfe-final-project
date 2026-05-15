"""
routers/overview.py — Group 9 (AgriDash)
GET /api/v1/dashboard/overview/*

Endpoints:
    GET /kpis           → KpiResponse   (6 summary KPI cards)
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.dashboard.filters import DashboardFilters, get_filters
from app.dashboard.schemas import ChartResponse, KpiResponse
from app.dashboard.services import overview_service as svc

router = APIRouter(prefix="/overview", tags=["Dashboard - Vue d'ensemble / نظرة عامة"])


@router.get("/kpis", response_model=KpiResponse)
def get_kpis(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """
    6 headline KPIs:
      - Total exploitations
      - Total SAU (Ha)
      - % surface irriguée
      - % recensements validés
      - % exploitants femmes
      - Total exploitants
    """
    return svc.get_kpis(db, filters)



