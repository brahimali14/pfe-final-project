"""
services/infrastructure_service.py — Group 9 (AgriDash)
Business logic for GET /api/v1/dashboard/infrastructure/*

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

_EXPL_JOIN = """
    JOIN communes     co ON e.commune_id      = co.id
    JOIN wilayas       w ON co.wilaya_id       = w.id
    JOIN recensements  r ON r.exploitation_id  = e.id
"""
_AGR_JOIN = """
    JOIN recensements  r  ON {tbl}.recensement_id  = r.id
    JOIN exploitations e  ON r.exploitation_id     = e.id
    JOIN communes     co  ON e.commune_id           = co.id
    JOIN wilayas       w  ON co.wilaya_id           = w.id
"""


def get_kpis(db: Session, filters: DashboardFilters) -> KpiResponse:
    try:
        where, params = build_where(filters.copy())

        sql_expl = f"""
            SELECT COUNT(DISTINCT e.id) AS total,
                   COUNT(DISTINCT e.id) FILTER (WHERE e.acces_reseau_electrique) AS avec_elec,
                   COUNT(DISTINCT e.id) FILTER (WHERE e.acces_internet)          AS avec_inet
            FROM exploitations e {_EXPL_JOIN} {where}
        """
        ex = db.execute(text(sql_expl), params).mappings().first()
        ex_tot = float(ex["total"] or 1)
        pct_elec = round(float(ex["avec_elec"] or 0) / ex_tot * 100, 1)
        pct_inet = round(float(ex["avec_inet"] or 0) / ex_tot * 100, 1)

        # Tracteur percentage
        tm_filter = ""
        tract_params = params.copy()
        if filters.type_materiel_id is not None:
            tm_filter = " AND tm2.id = :tm_id "
            tract_params["tm_id"] = filters.type_materiel_id

        sql_tract = f"""
            SELECT COUNT(DISTINCT e.id) AS total,
                   COUNT(DISTINCT e.id) FILTER (
                       WHERE EXISTS (
                           SELECT 1 FROM materiels m2
                           JOIN type_materiel tm2 ON m2.type_materiel_id = tm2.id
                           WHERE m2.recensement_id = r.id
                           {tm_filter}
                           AND LOWER(tm2.nom_fr) LIKE '%tracteur%' AND m2.nombre > 0
                       )
                   ) AS avec
            FROM exploitations e {_EXPL_JOIN} {where}
        """
        tr = db.execute(text(sql_tract), tract_params).mappings().first()
        pct_tractor = round(float(tr["avec"] or 0) / float(tr["total"] or 1) * 100, 1)

        # Total materiels
        agr_m = _AGR_JOIN.format(tbl='m')
        mat_params = params.copy()
        if filters.type_materiel_id is not None:
            sql_mat = f"SELECT COALESCE(SUM(m.nombre),0) AS t FROM materiels m JOIN type_materiel tm ON m.type_materiel_id = tm.id {agr_m} {where} AND tm.id = :tm_id"
            mat_params["tm_id"] = filters.type_materiel_id
        else:
            sql_mat = f"SELECT COALESCE(SUM(m.nombre),0) AS t FROM materiels m {agr_m} {where}"
        total_mat = float(
            db.execute(text(sql_mat), mat_params).mappings().first()["t"] or 0
        )

        # Total bâtiments surface
        agr_b = _AGR_JOIN.format(tbl='b')
        bat_params = params.copy()
        if filters.type_batiment_id is not None:
            sql_bat = f"SELECT COALESCE(SUM(b.surface),0) AS t FROM batiments b JOIN type_batiment tb ON b.type_batiment_id = tb.id {agr_b} {where} AND tb.id = :tb_id"
            bat_params["tb_id"] = filters.type_batiment_id
        else:
            sql_bat = f"SELECT COALESCE(SUM(b.surface),0) AS t FROM batiments b {agr_b} {where}"
        total_surf = float(
            db.execute(text(sql_bat), bat_params).mappings().first()["t"] or 0
        )

        return KpiResponse(
            items=[
                KpiItem(
                    key="pct_electricite",
                    label_fr="% Accès Électricité",
                    label_ar="% متصلة بالكهرباء",
                    value_fr=f"{pct_elec:.1f} %",
                    value_ar=f"{pct_elec:.1f} ٪",
                    numeric=pct_elec,
                    alert=False,
                    unit="%",
                    unit_ar="٪",
                ),
                KpiItem(
                    key="pct_tracteur",
                    label_fr="% avec Tracteur",
                    label_ar="% مستثمرات بجرار",
                    value_fr=f"{pct_tractor:.1f} %",
                    value_ar=f"{pct_tractor:.1f} ٪",
                    numeric=pct_tractor,
                    alert=False,
                    unit="%",
                    unit_ar="٪",
                ),
                KpiItem(
                    key="total_materiels",
                    label_fr="Total Matériels",
                    label_ar="إجمالي العتاد",
                    value_fr=f"{int(total_mat):,}",
                    value_ar=f"{int(total_mat):,}",
                    numeric=total_mat,
                    unit="unités",
                    unit_ar="وحدة",
                ),
                KpiItem(
                    key="batiments_m2",
                    label_fr="Surface Bâtiments (m²)",
                    label_ar="مساحة المباني (م²)",
                    value_fr=f"{total_surf:,.0f} m²",
                    value_ar=f"{total_surf:,.0f} م²",
                    numeric=total_surf,
                    unit="m²",
                    unit_ar="م²",
                ),
                KpiItem(
                    key="pct_internet",
                    label_fr="% Accès Internet",
                    label_ar="% الأنترنت",
                    value_fr=f"{pct_inet:.1f} %",
                    value_ar=f"{pct_inet:.1f} ٪",
                    numeric=pct_inet,
                    unit="%",
                    unit_ar="٪",
                ),
            ]
        )
    except Exception:
        return empty_kpi()


def get_materiels(db: Session, filters: DashboardFilters) -> ChartResponse:
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT tm.nom_fr, tm.nom_ar, COALESCE(SUM(m.nombre),0) AS total
            FROM materiels m JOIN type_materiel tm ON m.type_materiel_id = tm.id
            {_AGR_JOIN.format(tbl="m")} {where}
            GROUP BY tm.id, tm.nom_fr, tm.nom_ar ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="unités",
            unit_ar="وحدة",
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_batiments(db: Session, filters: DashboardFilters) -> ChartResponse:
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT tb.nom_fr, tb.nom_ar,
                   COALESCE(SUM(b.nombre),0) AS nb, COALESCE(SUM(b.surface),0) AS surf
            FROM batiments b JOIN type_batiment tb ON b.type_batiment_id = tb.id
            {_AGR_JOIN.format(tbl="b")} {where}
            GROUP BY tb.id, tb.nom_fr, tb.nom_ar ORDER BY surf DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["nb"]) for r in rows],
            data2=[float(r["surf"]) for r in rows],
            unit="unités / m²",
            unit_ar="وحدة / م²",
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_electricite(db: Session, filters: DashboardFilters) -> ChartResponse:
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT COUNT(DISTINCT e.id) AS total,
                    COUNT(DISTINCT e.id) FILTER (WHERE e.acces_reseau_electrique) AS avec
            FROM exploitations e {_EXPL_JOIN} {where}
        """
        row = db.execute(text(sql), params).mappings().first()
        total = float(row["total"] or 0)
        avec = float(row["avec"] or 0)
        pct = round(avec / total * 100, 1) if total > 0 else 0.0
        return ChartResponse(
            labels=["Avec électricité", "Sans électricité"],
            labels_ar=["مع الكهرباء", "بدون كهرباء"],
            data=[avec, total - avec],
            unit="exploitations",
            unit_ar="مستثمرة",
            alert=False,
            meta={"pct_avec": pct},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_internet(db: Session, filters: DashboardFilters) -> ChartResponse:
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT COUNT(DISTINCT e.id) AS total,
                    COUNT(DISTINCT e.id) FILTER (WHERE e.acces_internet) AS avec
            FROM exploitations e {_EXPL_JOIN} {where}
        """
        row = db.execute(text(sql), params).mappings().first()
        total = float(row["total"] or 0)
        avec = float(row["avec"] or 0)
        return ChartResponse(
            labels=["Avec internet", "Sans internet"],
            labels_ar=["مع الإنترنت", "بدون إنترنت"],
            data=[avec, total - avec],
            unit="exploitations",
            unit_ar="مستثمرة",
            meta={"pct_avec": round(avec / total * 100, 1) if total > 0 else 0},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_tractor_taux(db: Session, filters: DashboardFilters) -> ChartResponse:
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT COUNT(DISTINCT e.id) AS total,
                   COUNT(DISTINCT e.id) FILTER (
                       WHERE EXISTS (
                           SELECT 1 FROM materiels m2
                           JOIN type_materiel tm2 ON m2.type_materiel_id = tm2.id
                           WHERE m2.recensement_id = r.id
                             AND LOWER(tm2.nom_fr) LIKE '%tracteur%' AND m2.nombre > 0
                       )
                    ) AS avec
            FROM exploitations e {_EXPL_JOIN} {where}
        """
        row = db.execute(text(sql), params).mappings().first()
        total = float(row["total"] or 0)
        avec = float(row["avec"] or 0)
        pct = round(avec / total * 100, 1) if total > 0 else 0.0
        return ChartResponse(
            labels=["Avec tracteur", "Sans tracteur"],
            labels_ar=["مع جرار", "بدون جرار"],
            data=[avec, total - avec],
            unit="exploitations",
            unit_ar="مستثمرة",
            alert=False,
            meta={"pct_avec": pct},
        )
    except Exception as exc:
        return empty_chart(str(exc))


