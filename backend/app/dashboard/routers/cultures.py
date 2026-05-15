"""
routers/cultures.py — Group 9 (AgriDash)
GET /api/v1/dashboard/cultures/*

Endpoints:
    GET /kpis               → KpiResponse   (5 KPI cards)
    GET /top10              → ChartResponse (horizontal bar — top 10 cultures by total surface)
    GET /arbres             → ChartResponse (doughnut — tree species distribution)
    GET /intrants           → ChartResponse (horizontal bar — intrant usage rates)
    GET /irrigue-sec        → ChartResponse (stacked bar — irrigué vs sec per culture)
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.config.database import get_db
from app.dashboard.filters import DashboardFilters, get_filters
from app.dashboard.schemas import ChartResponse, KpiResponse
from app.dashboard.services import cultures_service as svc

router = APIRouter(prefix="/cultures", tags=["Dashboard - Cultures / المحاصيل"])


@router.get("/kpis", response_model=KpiResponse)
def get_kpis(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """
    5 KPIs:
      - Total surface céréales (Ha)
      - Surface blé dur (Ha)
      - % semences certifiées
      - Total arbres fruitiers
      - Surface maraîchage (Ha)
    """
    return svc.get_kpis(db, filters)



@router.get("/top10", response_model=ChartResponse)
def top10(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Horizontal bar — top 10 culture types by total surface (sec + irrigué)."""
    return svc.get_top10(db, filters)


@router.get("/arbres", response_model=ChartResponse)
def arbres(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Doughnut — distribution of arboricultural species by tree count."""
    return svc.get_arbres(db, filters)


@router.get("/intrants", response_model=ChartResponse)
def intrants(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Horizontal bar — % of exploitations using each intrant type."""
    return svc.get_intrants(db, filters)



@router.get("/irrigue-sec", response_model=ChartResponse)
def irrigue_sec(
    db: Session = Depends(get_db),
    filters: DashboardFilters = Depends(get_filters),
):
    """Stacked bar — irrigué vs sec surface per culture category."""
    return svc.get_irrigue_sec(db, filters)
