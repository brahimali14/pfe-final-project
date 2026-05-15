"""
routers/infrastructure.py — Group 9 (AgriDash)
GET /api/v1/dashboard/infrastructure/*

Endpoints:
    GET /kpis           → KpiResponse   (5 KPI cards)
    GET /materiels      → ChartResponse (horizontal bar — equipment count by type)
    GET /batiments      → ChartResponse (bar — building count/surface by type)
    GET /electricite    → ChartResponse (doughnut — % farms with grid electricity)
    GET /internet       → ChartResponse (doughnut — % farms with internet access)
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.config.database import get_db
from app.dashboard.filters import DashboardFilters, get_filters
from app.dashboard.schemas import ChartResponse, KpiResponse
from app.dashboard.services import infrastructure_service as svc

router = APIRouter(
    prefix="/infrastructure",
    tags=["Dashboard - Infrastructure / البنية التحتية"],
)


@router.get("/kpis", response_model=KpiResponse)
def get_kpis(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """
    5 KPIs:
      - % exploitations avec électricité réseau  (alert < 70%)
      - % exploitations avec tracteur            (alert < 40%)
      - Total matériels agricoles
      - Total bâtiments agricoles (m²)
      - % exploitations avec internet
    """
    return svc.get_kpis(db, filters)


@router.get("/materiels", response_model=ChartResponse)
def materiels(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Horizontal bar — total equipment count by type (tracteur, moissonneuse…)."""
    return svc.get_materiels(db, filters)


@router.get("/batiments", response_model=ChartResponse)
def batiments(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Bar — building count and total surface (m²) by building type."""
    return svc.get_batiments(db, filters)


@router.get("/energie", response_model=ChartResponse)
def electricite(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Doughnut — share of farms with vs without electrical grid access. Alert if < 70%."""
    return svc.get_electricite(db, filters)


@router.get("/internet", response_model=ChartResponse)
def internet(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Doughnut — share of farms with vs without internet connectivity."""
    return svc.get_internet(db, filters)





