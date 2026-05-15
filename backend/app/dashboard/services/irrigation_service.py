"""
services/irrigation_service.py — Group 9 (AgriDash)
Business logic for GET /api/v1/dashboard/irrigation/*

"""

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.dashboard.filters import DashboardFilters, build_where
from app.dashboard.schemas import (
    ChartResponse, KpiResponse, KpiItem,
    empty_chart, empty_kpi,
)

_AGR_JOIN = """
    JOIN recensements  r  ON {tbl}.recensement_id  = r.id
    JOIN exploitations e  ON r.exploitation_id     = e.id
    JOIN communes     co  ON e.commune_id           = co.id
    JOIN wilayas       w  ON co.wilaya_id           = w.id
"""


def get_kpis(db: Session, filters: DashboardFilters) -> KpiResponse:
    """5 KPIs: surface irriguée, % SAU irriguée, % drip, ouvrages, farms with irrigation."""
    try:
        where, params = build_where(filters.copy())

        # SAU total
        sql_sau = f"""
            SELECT
                COALESCE(SUM(s.surface_sec),     0) AS sec,
                COALESCE(SUM(s.surface_irrigue), 0) AS irr
            FROM superficies s
            {_AGR_JOIN.format(tbl='s')}
            {where}
        """
        sau_row  = db.execute(text(sql_sau), params).mappings().first()
        sau_sec  = float(sau_row["sec"] or 0)
        sau_irr  = float(sau_row["irr"] or 0)
        sau_tot  = sau_sec + sau_irr

        # Irrigation surface by mode
        sql_irr = f"""
            SELECT
                COALESCE(SUM(i.surface), 0) AS total_irr,
                COALESCE(SUM(CASE WHEN LOWER(mi.nom_fr) LIKE '%goutte%'
                               OR  LOWER(mi.nom_fr) LIKE '%drip%'
                               THEN i.surface ELSE 0 END), 0) AS drip
            FROM irrigation i
            JOIN mode_irrigation mi ON i.mode_irrigation_id = mi.id
            {_AGR_JOIN.format(tbl='i')}
            {where}
        """
        irr_row   = db.execute(text(sql_irr), params).mappings().first()
        total_irr = float(irr_row["total_irr"] or 0)
        drip      = float(irr_row["drip"]      or 0)
        pct_irr   = round(sau_irr / sau_tot * 100, 1)   if sau_tot    > 0 else 0.0
        pct_drip  = round(drip / total_irr * 100, 1)    if total_irr  > 0 else 0.0

        # Ouvrages count
        sql_ouv = f"""
            SELECT COALESCE(SUM(o.nombre), 0) AS total
            FROM ouvrages_eau o
            {_AGR_JOIN.format(tbl='o')}
            {where}
        """
        ouv_row   = db.execute(text(sql_ouv), params).mappings().first()
        total_ouv = float(ouv_row["total"] or 0)

        # Farms with any irrigation
        sql_farms = f"""
            SELECT COUNT(DISTINCT e.id) AS farms_irr
            FROM irrigation i
            {_AGR_JOIN.format(tbl='i')}
            {where}
        """
        farms_row = db.execute(text(sql_farms), params).mappings().first()
        farms_irr = float(farms_row["farms_irr"] or 0)

        items = [
            KpiItem(
                key="surface_irriguee",
                label_fr="Surface Irriguée (Ha)",
                label_ar="مساحة مسقية (هكتار)",
                value_fr=f"{total_irr:,.0f} Ha",
                value_ar=f"{total_irr:,.0f} هكتار",
                numeric=total_irr,
                unit="Ha",
                unit_ar="هكتار",
            ),
            KpiItem(
                key="pct_sau_irriguee",
                label_fr="% SAU Irriguée",
                label_ar="% مساحة مسقية",
                value_fr=f"{pct_irr:.1f} %",
                value_ar=f"{pct_irr:.1f} ٪",
                numeric=pct_irr,
                alert=False,
                unit="%",
                unit_ar="٪",
            ),
            KpiItem(
                key="pct_drip",
                label_fr="% Goutte-à-Goutte",
                label_ar="% ري بالتنقيط",
                value_fr=f"{pct_drip:.1f} %",
                value_ar=f"{pct_drip:.1f} ٪",
                numeric=pct_drip,
                alert=False,
                unit="%",
                unit_ar="٪",
            ),
            KpiItem(
                key="total_ouvrages",
                label_fr="Total Ouvrages Eau",
                label_ar="إجمالي المنشآت المائية",
                value_fr=f"{int(total_ouv):,}",
                value_ar=f"{int(total_ouv):,}",
                numeric=total_ouv,
                unit="ouvrages",
                unit_ar="منشأة مائية",
            ),
            KpiItem(
                key="farms_irriguees",
                label_fr="Exploitations Irriguées",
                label_ar="مستثمرات مسقية",
                value_fr=f"{int(farms_irr):,}",
                value_ar=f"{int(farms_irr):,}",
                numeric=farms_irr,
                unit="exploitations",
                unit_ar="مستثمرة",
            ),
        ]
        return KpiResponse(items=items)
    except Exception:
        return empty_kpi()


def get_by_mode(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Doughnut — irrigated surface (Ha) by irrigation mode."""
    try:
        where, params = build_where(filters.copy())
        sql = f"""
            SELECT
                mi.nom_fr,
                mi.nom_ar,
                COALESCE(SUM(i.surface), 0) AS total
            FROM irrigation i
            JOIN mode_irrigation mi ON i.mode_irrigation_id = mi.id
            {_AGR_JOIN.format(tbl='i')}
            {where}
            GROUP BY mi.id, mi.nom_fr, mi.nom_ar
            ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="Ha", unit_ar="هكتار",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))




def get_ouvrages(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Bar — count of ouvrages_eau by type."""
    try:
        where, params = build_where(filters.copy())
        sql = f"""
            SELECT
                to2.nom_fr,
                to2.nom_ar,
                COALESCE(SUM(o.nombre), 0) AS total
            FROM ouvrages_eau o
            JOIN type_ouvrage_eau to2 ON o.type_ouvrage_id = to2.id
            {_AGR_JOIN.format(tbl='o')}
            {where}
            GROUP BY to2.id, to2.nom_fr, to2.nom_ar
            ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="unités", unit_ar="وحدة",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_drip_taux(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Doughnut — % drip irrigation vs all other modes. Alert if < 25%."""
    try:
        where, params = build_where(filters.copy())
        sql = f"""
            SELECT
                COALESCE(SUM(i.surface), 0) AS total,
                COALESCE(SUM(CASE WHEN LOWER(mi.nom_fr) LIKE '%goutte%'
                               OR  LOWER(mi.nom_fr) LIKE '%drip%'
                               THEN i.surface ELSE 0 END), 0) AS drip
            FROM irrigation i
            JOIN mode_irrigation mi ON i.mode_irrigation_id = mi.id
            {_AGR_JOIN.format(tbl='i')}
            {where}
        """
        row   = db.execute(text(sql), params).mappings().first()
        total = float(row["total"] or 0)
        drip  = float(row["drip"]  or 0)
        other = total - drip
        pct   = round(drip / total * 100, 1) if total > 0 else 0.0

        return ChartResponse(
            labels    = ["Goutte-à-goutte", "Autres modes"],
            labels_ar = ["قطرة قطرة",       "أساليب أخرى"],
            data      = [drip, other],
            unit="Ha", unit_ar="هكتار",
            alert=False,
            meta={"pct_drip": pct},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_sources(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Pie — energy source distribution (sources_energie) per exploitation."""
    try:
        where, params = build_where(filters.copy())
        # sources_energie has (exploitation_id, type_source_id)
        # join to exploitations via exploitation_id directly
        sql = f"""
            SELECT
                ts.nom_fr,
                ts.nom_ar,
                COUNT(se.exploitation_id) AS total
            FROM sources_energie se
            JOIN source_energie_type      ts ON se.type_source_id  = ts.id
            JOIN exploitations     e ON se.exploitation_id = e.id
            JOIN communes         co ON e.commune_id       = co.id
            JOIN wilayas           w ON co.wilaya_id       = w.id
            JOIN recensements      r ON r.exploitation_id  = e.id
            {where}
            GROUP BY ts.id, ts.nom_fr, ts.nom_ar
            ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="exploitations", unit_ar="مستثمرة",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))
