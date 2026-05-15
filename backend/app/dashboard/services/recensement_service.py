"""
services/recensement_service.py — Group 9 (AgriDash)
Business logic for GET /api/v1/dashboard/recensement/*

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

_JOIN = """
    JOIN exploitations e  ON r.exploitation_id = e.id
    JOIN communes     co  ON e.commune_id       = co.id
    JOIN wilayas       w  ON co.wilaya_id       = w.id
"""


def get_kpis(db: Session, filters: DashboardFilters) -> KpiResponse:
    """5 KPIs: total, % validés, % en attente contrôle, % rejetés, nbre agents."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                COUNT(*)                                        AS total,
                COUNT(*) FILTER (WHERE r.status_id = 4)        AS valides,
                COUNT(*) FILTER (WHERE r.status_id = 3)        AS controle,
                COUNT(*) FILTER (WHERE r.status_id = 5)        AS rejetes,
                COUNT(DISTINCT r.recenseur_id)                  AS agents
            FROM recensements r {_JOIN} {where}
        """
        row = db.execute(text(sql), params).mappings().first()
        total = float(row["total"] or 1)

        pct_val = round(float(row["valides"] or 0) / total * 100, 1)
        pct_ctrl = round(float(row["controle"] or 0) / total * 100, 1)
        pct_rej = round(float(row["rejetes"] or 0) / total * 100, 1)
        agents = float(row["agents"] or 0)

        return KpiResponse(
            items=[
                KpiItem(
                    key="total_recensements",
                    label_fr="Total Recensements",
                    label_ar="إجمالي الإحصاءات",
                    value_fr=str(int(total)),
                    value_ar=str(int(total)),
                    numeric=total,
                    unit="recensements",
                    unit_ar="إحصاء",
                ),
                KpiItem(
                    key="pct_valides",
                    label_fr="% Validées",
                    label_ar="% مصادق عليها",
                    value_fr=f"{pct_val:.1f} %",
                    value_ar=f"{pct_val:.1f} ٪",
                    numeric=pct_val,
                    alert=False,
                    unit="%",
                    unit_ar="٪",
                ),
                KpiItem(
                    key="pct_en_attente_ctrl",
                    label_fr="% En attente contrôle",
                    label_ar="% قيد المراقبة",
                    value_fr=f"{pct_ctrl:.1f} %",
                    value_ar=f"{pct_ctrl:.1f} ٪",
                    numeric=pct_ctrl,
                    alert=False,
                    unit="%",
                    unit_ar="٪",
                ),
                KpiItem(
                    key="pct_rejetes",
                    label_fr="% Rejetées",
                    label_ar="% مرفوضة",
                    value_fr=f"{pct_rej:.1f} %",
                    value_ar=f"{pct_rej:.1f} ٪",
                    numeric=pct_rej,
                    alert=False,
                    unit="%",
                    unit_ar="٪",
                ),
            ]
        )
    except Exception:
        return empty_kpi()


def get_pipeline(db: Session, filters: DashboardFilters) -> ChartResponse:
    """
    Stacked horizontal bar — single bar showing % per status across full width.
    Labels = status names (5 items). Data = % for each status.
    Frontend: single-label stacked bar (see SKILLS.md SKILL 03).
    """
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                COUNT(*)                                    AS total,
                COUNT(*) FILTER (WHERE r.status_id = 1)    AS en_cours,
                COUNT(*) FILTER (WHERE r.status_id = 2)    AS recense,
                COUNT(*) FILTER (WHERE r.status_id = 3)    AS controle,
                COUNT(*) FILTER (WHERE r.status_id = 4)    AS valide,
                COUNT(*) FILTER (WHERE r.status_id = 5)    AS rejete
            FROM recensements r {_JOIN} {where}
        """
        row = db.execute(text(sql), params).mappings().first()
        total = float(row["total"] or 1)

        def pct(key: str) -> float:
            return round(float(row[key] or 0) / total * 100, 2)

        return ChartResponse(
            labels=["En cours", "Recensé", "Contrôlé", "Validé", "Rejeté"],
            labels_ar=["جارٍ", "مُحصى", "مُراقَب", "مُعتمَد", "مرفوض"],
            data=[
                pct("en_cours"),
                pct("recense"),
                pct("controle"),
                pct("valide"),
                pct("rejete"),
            ],
            unit="%",
            unit_ar="٪",
            meta={"total": int(total)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_daily(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Line — daily count of recensements by date_recensement."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                r.date_recensement::text AS jour,
                COUNT(*)                 AS total
            FROM recensements r {_JOIN} {where}
            GROUP BY r.date_recensement
            ORDER BY r.date_recensement
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["jour"] for r in rows],
            labels_ar=[r["jour"] for r in rows],  # dates same in both languages
            data=[float(r["total"]) for r in rows],
            unit="recensements",
            unit_ar="إحصاء",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_wilayas_taux(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Horizontal bar — % Validé recensements per wilaya."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                w.nom_fr,
                w.nom_ar,
                COUNT(*)                                      AS total,
                COUNT(*) FILTER (WHERE r.status_id = 4)      AS valides
            FROM recensements r {_JOIN} {where}
            GROUP BY w.nom_fr, w.nom_ar
            ORDER BY (COUNT(*) FILTER (WHERE r.status_id = 4)::float / NULLIF(COUNT(*),0)) DESC
        """
        rows = db.execute(text(sql), params).mappings().all()

        def taux(r) -> float:
            t = float(r["total"] or 0)
            return round(float(r["valides"] or 0) / t * 100, 1) if t > 0 else 0.0

        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[taux(r) for r in rows],
            unit="%",
            unit_ar="٪",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_agents(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Horizontal bar — number of census forms per recenseur (agent ID)."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                r.recenseur_id,
                COUNT(*) AS total
            FROM recensements r {_JOIN} {where}
            GROUP BY r.recenseur_id
            ORDER BY total DESC
            LIMIT 20
        """
        rows = db.execute(text(sql), params).mappings().all()
        labels = [f"Agent {r['recenseur_id']}" for r in rows]
        return ChartResponse(
            labels=labels,
            labels_ar=labels,
            data=[float(r["total"]) for r in rows],
            unit="recensements",
            unit_ar="إحصاء",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_statuts(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Pie — overall count per recensement status."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                rs.nom_fr,
                rs.nom_ar,
                COUNT(*) AS total
            FROM recensements r
            JOIN recensement_status rs ON r.status_id = rs.id
            {_JOIN} {where}
            GROUP BY rs.id, rs.nom_fr, rs.nom_ar
            ORDER BY rs.id
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="recensements",
            unit_ar="إحصاء",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))
