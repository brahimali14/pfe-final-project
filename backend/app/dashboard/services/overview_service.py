"""
services/overview_service.py — Group 9 (AgriDash)
Business logic for GET /api/v1/dashboard/overview/*

"""

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.dashboard.filters import DashboardFilters, build_where
from app.dashboard.schemas import (
    ChartResponse,
    KpiResponse,
    KpiItem,
    empty_chart,
    empty_kpi,
)
from app.dashboard.services.cheptel_service import get_total_ovins


# ── helpers ───────────────────────────────────────────────────────────────────

# Standard JOIN chain assumed by every query in this service:
#   FROM exploitations e
#   JOIN communes      co ON e.commune_id     = co.id
#   JOIN wilayas       w  ON co.wilaya_id     = w.id
#   JOIN recensements  r  ON r.exploitation_id = e.id
#   {where}

# ═══════════════════════════════════════════════════════════════════════════════


def get_kpis(db: Session, filters: DashboardFilters) -> KpiResponse:
    """
    6 headline KPIs:
      1. total_exploitations   — COUNT(e.id)
      2. total_sau_ha          — SUM surface SAU (type_superficie_id=1 convention)
      3. pct_irrigue           — irrigated / total SAU %    alert < 20%
      4. pct_valide            — Validé / total recens %    alert < 80%
      5. pct_femmes            — female exploitants %       alert < 10%
      6. total_exploitants     — COUNT DISTINCT exploitant_id
    """
    try:
        meta = {}
        
        # Completely ignore frontend filters.campagne_id for Overview
        # Always force the latest validated campaign
        sql_latest = "SELECT id, nom_fr, nom_ar, annee FROM recensement_campagne ORDER BY date_fin DESC NULLS LAST, id DESC LIMIT 1"
        latest_row = db.execute(text(sql_latest)).mappings().first()
        
        active_campagne_id = None
        if latest_row:
            active_campagne_id = latest_row["id"]
            meta["campaign_name_fr"] = latest_row["nom_fr"]
            meta["campaign_name_ar"] = latest_row["nom_ar"]
            meta["campaign_year"] = latest_row["annee"]
            meta["implicit_campaign"] = True

        # Overview KPIs must remain global (no wilaya/commune filters),
        # but MUST respect the forced latest campagne_id.
        global_filters = DashboardFilters(campagne_id=active_campagne_id)
        where, params = build_where(global_filters)

        # --- total exploitations & exploitants ---
        sql_counts = f"""
            SELECT
                COUNT(DISTINCT e.id)            AS total_expl,
                COUNT(DISTINCT e.exploitant_id) AS total_exploit
            FROM exploitations e
            JOIN communes     co ON e.commune_id      = co.id
            JOIN wilayas       w ON co.wilaya_id       = w.id
            JOIN recensements  r ON r.exploitation_id  = e.id
            {where}
        """
        row = db.execute(text(sql_counts), params).mappings().first()
        total_expl = float(row["total_expl"] or 0)
        total_exploit = float(row["total_exploit"] or 0)

        # --- SAU totals (sec + irrigué) ---
        sql_sau = f"""
            SELECT
                COALESCE(SUM(s.surface_sec),     0) AS sau_sec,
                COALESCE(SUM(s.surface_irrigue), 0) AS sau_irr
            FROM superficies s
            JOIN recensements  r  ON s.recensement_id = r.id
            JOIN exploitations e  ON r.exploitation_id = e.id
            JOIN communes     co  ON e.commune_id      = co.id
            JOIN wilayas       w  ON co.wilaya_id      = w.id
            {where}
        """
        sau_row = db.execute(text(sql_sau), params).mappings().first()
        sau_sec = float(sau_row["sau_sec"] or 0)
        sau_irr = float(sau_row["sau_irr"] or 0)
        sau_total = sau_sec + sau_irr
        pct_irrigue = round(sau_irr / sau_total * 100, 1) if sau_total > 0 else 0.0

        # --- % validés ---
        sql_status = f"""
            SELECT
                COUNT(*)                                        AS total,
                COUNT(*) FILTER (WHERE r.status_id = 4)        AS valides
            FROM recensements  r
            JOIN exploitations e  ON r.exploitation_id = e.id
            JOIN communes     co  ON e.commune_id      = co.id
            JOIN wilayas       w  ON co.wilaya_id      = w.id
            {where}
        """
        st_row = db.execute(text(sql_status), params).mappings().first()
        total_r = float(st_row["total"] or 0)
        valides = float(st_row["valides"] or 0)
        pct_valide = round(valides / total_r * 100, 1) if total_r > 0 else 0.0

        # --- % femmes (sexe_id = 2 by convention) ---
        sql_sexe = f"""
            SELECT
                COUNT(DISTINCT e.exploitant_id)                                 AS total,
                COUNT(DISTINCT e.exploitant_id) FILTER (WHERE ex.sexe_id = 2)   AS femmes
            FROM exploitations e
            JOIN exploitants   ex ON e.exploitant_id  = ex.id
            JOIN communes      co ON e.commune_id     = co.id
            JOIN wilayas        w ON co.wilaya_id     = w.id
            JOIN recensements   r ON r.exploitation_id = e.id
            {where}
        """
        sx_row = db.execute(text(sql_sexe), params).mappings().first()
        sx_total = float(sx_row["total"] or 0)
        sx_femmes = float(sx_row["femmes"] or 0)
        pct_femmes = round(sx_femmes / sx_total * 100, 1) if sx_total > 0 else 0.0

        # --- total campagnes ---
        sql_campagnes = "SELECT COUNT(*) AS total_camp FROM recensement_campagne"
        camp_row = db.execute(text(sql_campagnes)).mappings().first()
        total_campagnes = float(camp_row["total_camp"] or 0)

        # --- total ovins ---
        # Pass the global_filters (which has only campagne_id) to get global ovins for the same campaign
        total_ovins = get_total_ovins(db, global_filters)

        items = [
            KpiItem(
                key="total_exploitations",
                label_fr="Total Exploitations",
                label_ar="إجمالي المستثمرات",
                value_fr=str(int(total_expl)),
                value_ar=str(int(total_expl)),
                numeric=total_expl,
                unit="exploitations",
                unit_ar="مستثمرة",
            ),
            KpiItem(
                key="total_sau_ha",
                label_fr="SAU Totale (Ha)",
                label_ar="المساحة الزراعية (هكتار)",
                value_fr=f"{sau_total:,.0f} Ha",
                value_ar=f"{sau_total:,.0f} هكتار",
                numeric=sau_total,
                unit="Ha",
                unit_ar="هكتار",
            ),
            KpiItem(
                key="pct_irrigue",
                label_fr="% Surface Irriguée",
                label_ar="% مساحة مسقية",
                value_fr=f"{pct_irrigue:.1f} %",
                value_ar=f"{pct_irrigue:.1f} ٪",
                numeric=pct_irrigue,
                alert=False,
                unit="%",
                unit_ar="٪",
            ),
            KpiItem(
                key="pct_valide",
                label_fr="Taux Recensement",
                label_ar="نسبة الإحصاء",
                value_fr=f"{pct_valide:.1f} %",
                value_ar=f"{pct_valide:.1f} ٪",
                numeric=pct_valide,
                alert=False,
                unit="%",
                unit_ar="٪",
            ),
            KpiItem(
                key="pct_femmes",
                label_fr="% Exploitantes Agricoles",
                label_ar="% مستثمرات فلاحية",
                value_fr=f"{pct_femmes:.1f} %",
                value_ar=f"{pct_femmes:.1f} ٪",
                numeric=pct_femmes,
                alert=False,
                unit="%",
                unit_ar="٪",
            ),
            KpiItem(
                key="total_exploitants",
                label_fr="Total Exploitants",
                label_ar="إجمالي الفلاحين",
                value_fr=str(int(total_exploit)),
                value_ar=str(int(total_exploit)),
                numeric=total_exploit,
                unit="exploitants",
                unit_ar="مستغل",
            ),
            KpiItem(
                key="total_campagnes",
                label_fr="Campagnes statistiques",
                label_ar="الحملات الإحصائية",
                value_fr=str(int(total_campagnes)),
                value_ar=str(int(total_campagnes)),
                numeric=total_campagnes,
                unit="campagnes",
                unit_ar="حملة",
            ),
            KpiItem(
                key="total_ovins",
                label_fr="Ovins",
                label_ar="الأغنام",
                value_fr=str(int(total_ovins)),
                value_ar=str(int(total_ovins)),
                numeric=total_ovins,
                unit="têtes",
                unit_ar="رأس",
            ),
        ]
        return KpiResponse(items=items, meta=meta)

    except Exception as exc:
        return empty_kpi(str(exc))


def get_top_wilayas(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Horizontal bar — top wilayas by exploitation count (max 15)."""
    try:
        where, params = build_where(filters.copy())
        sql = f"""
            SELECT
                w.nom_fr,
                w.nom_ar,
                COUNT(DISTINCT e.id) AS total
            FROM exploitations e
            JOIN communes     co ON e.commune_id      = co.id
            JOIN wilayas       w ON co.wilaya_id       = w.id
            JOIN recensements  r ON r.exploitation_id  = e.id
            {where}
            GROUP BY w.nom_fr, w.nom_ar
            ORDER BY total DESC
            LIMIT 15
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="exploitations",
            unit_ar="مستثمرة",
            alert=False,
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_sau_types(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Doughnut — SAU (Ha) broken down by type_superficie (sec + irrigué summed per type)."""
    try:
        where, params = build_where(filters.copy())
        sql = f"""
            SELECT
                ts.nom_fr,
                ts.nom_ar,
                COALESCE(SUM(s.surface_sec),     0) AS sec,
                COALESCE(SUM(s.surface_irrigue), 0) AS irr
            FROM superficies s
            JOIN type_superficie   ts ON s.type_superficie_id = ts.id
            JOIN recensements       r ON s.recensement_id      = r.id
            JOIN exploitations      e ON r.exploitation_id     = e.id
            JOIN communes          co ON e.commune_id          = co.id
            JOIN wilayas            w ON co.wilaya_id          = w.id
            {where}
            GROUP BY ts.id, ts.nom_fr, ts.nom_ar
            ORDER BY (SUM(s.surface_sec) + SUM(s.surface_irrigue)) DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["sec"]) + float(r["irr"]) for r in rows],
            unit="Ha",
            unit_ar="هكتار",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_activite(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Pie — distribution by activite_exploitation type."""
    try:
        where, params = build_where(filters.copy())
        sql = f"""
            SELECT
                ae.nom_fr,
                ae.nom_ar,
                COUNT(DISTINCT e.id) AS total
            FROM exploitations          e
            JOIN activite_exploitation ae ON e.activite_exploitation_id = ae.id
            JOIN communes              co ON e.commune_id               = co.id
            JOIN wilayas                w ON co.wilaya_id               = w.id
            JOIN recensements           r ON r.exploitation_id          = e.id
            {where}
            GROUP BY ae.id, ae.nom_fr, ae.nom_ar
            ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="exploitations",
            unit_ar="مستثمرة",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_sau_trend(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Line — total SAU (Ha) per wilaya sorted descending (proxy for trend/leaderboard)."""
    try:
        where, params = build_where(filters.copy())
        sql = f"""
            SELECT
                w.nom_fr,
                w.nom_ar,
                COALESCE(SUM(s.surface_sec + s.surface_irrigue), 0) AS sau_total
            FROM superficies s
            JOIN recensements  r  ON s.recensement_id  = r.id
            JOIN exploitations e  ON r.exploitation_id = e.id
            JOIN communes     co  ON e.commune_id      = co.id
            JOIN wilayas       w  ON co.wilaya_id      = w.id
            {where}
            GROUP BY w.nom_fr, w.nom_ar
            ORDER BY sau_total DESC
            LIMIT 15
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["sau_total"]) for r in rows],
            unit="Ha",
            unit_ar="هكتار",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))
