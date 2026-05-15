"""
routers/irrigation.py — Group 9 (AgriDash)
GET /api/v1/dashboard/irrigation/*

Endpoints:
    GET /kpis           → KpiResponse   (5 KPI cards)
    GET /by-mode        → ChartResponse (doughnut — irrigated surface by mode)
    GET /ouvrages       → ChartResponse (bar — water infrastructure count by type)
    GET /sources        → ChartResponse (pie — energy source distribution for pumping)
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.config.database import get_db
from app.dashboard.filters import DashboardFilters, get_filters
from app.dashboard.schemas import ChartResponse, KpiResponse
from app.dashboard.services import irrigation_service as svc

router = APIRouter(prefix="/irrigation", tags=["Dashboard - Irrigation / السقي"])


@router.get("/kpis", response_model=KpiResponse)
def get_kpis(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """
    5 KPIs:
      - Total surface irriguée (Ha)
      - % surface irriguée / SAU
      - % goutte-à-goutte
      - Total ouvrages d'eau
      - Nbre exploitations avec irrigation
    """
    return svc.get_kpis(db, filters)


@router.get("/by-mode", response_model=ChartResponse)
def by_mode(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Doughnut — irrigated surface (Ha) by irrigation mode (goutte-à-goutte, aspersion, gravité…)."""
    return svc.get_by_mode(db, filters)



@router.get("/ouvrages", response_model=ChartResponse)
def ouvrages(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Bar — count of water infrastructure (ouvrages_eau) by type."""
    return svc.get_ouvrages(db, filters)



@router.get("/sources", response_model=ChartResponse)
def sources(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Pie — distribution of energy sources (sources_energie) used by exploitations."""
    return svc.get_sources(db, filters)
