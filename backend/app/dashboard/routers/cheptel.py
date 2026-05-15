"""
routers/cheptel.py — Group 9 (AgriDash)
GET /api/v1/dashboard/cheptel/*

Endpoints:
    GET /kpis           → KpiResponse   (5 KPI cards)
    GET /by-species     → ChartResponse (horizontal bar — total heads by animal species)
    GET /bovins         → ChartResponse (grouped bar — bovin categories)
    GET /aviculture     → ChartResponse (bar — poultry by type: ponte vs chair)
    GET /apiculture     → ChartResponse (bar — ruches total vs pleine)
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.config.database import get_db
from app.dashboard.filters import DashboardFilters, get_filters
from app.dashboard.schemas import ChartResponse, KpiResponse
from app.dashboard.services import cheptel_service as svc

router = APIRouter(prefix="/cheptel", tags=["Dashboard - Cheptel / الثروة الحيوانية"])


@router.get("/kpis", response_model=KpiResponse)
def get_kpis(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """
    5 KPIs:
      - Total têtes ovins
      - Total bovins
      - Total camelins
      - Total ruches
      - Total volailles
    """
    return svc.get_kpis(db, filters)


@router.get("/by-species", response_model=ChartResponse)
def by_species(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Horizontal bar — total livestock heads by animal species."""
    return svc.get_by_species(db, filters)


@router.get("/bovins", response_model=ChartResponse)
def bovins(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Grouped bar — bovin head count by category (vaches, taureaux, veaux…)."""
    return svc.get_bovins(db, filters)


@router.get("/aviculture", response_model=ChartResponse)
def aviculture(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Bar — poultry units by type: nb_ponte vs nb_chaire."""
    return svc.get_aviculture(db, filters)


@router.get("/apiculture", response_model=ChartResponse)
def apiculture(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Bar — nb_ruches_total vs nb_ruches_pleine by ruche type."""
    return svc.get_apiculture(db, filters)


