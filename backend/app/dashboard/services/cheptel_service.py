"""
services/cheptel_service.py — Group 9 (AgriDash)
Business logic for GET /api/v1/dashboard/cheptel/*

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

_AGR_JOIN = """
    JOIN recensements  r  ON {tbl}.recensement_id  = r.id
    JOIN exploitations e  ON r.exploitation_id     = e.id
    JOIN communes     co  ON e.commune_id           = co.id
    JOIN wilayas       w  ON co.wilaya_id           = w.id
"""


def get_total_ovins(db: Session, filters: DashboardFilters) -> float:
    try:
        where, params = build_where(filters.copy())
        sql = f"""
            SELECT
                COALESCE(SUM(ch.nombre_total), 0) AS ovins
            FROM cheptel ch
            JOIN type_animal at2 ON ch.animal_type_id = at2.id
            {_AGR_JOIN.format(tbl="ch")}
            {where} AND LOWER(at2.nom_fr) LIKE '%ovin%'
        """
        row = db.execute(text(sql), params).mappings().first()
        return float(row["ovins"] or 0)
    except Exception:
        return 0.0



def get_kpis(db: Session, filters: DashboardFilters) -> KpiResponse:
    """5 KPIs: ovins, bovins, camelins, ruches, volailles (total heads)."""
    try:
        where, params = build_where(filters.copy())

        # animal_type names — use ILIKE patterns; adjust if your seed data differs
        sql = f"""
            SELECT
                COALESCE(SUM(CASE WHEN LOWER(at2.nom_fr) LIKE '%bovin%'
                                THEN ch.nombre_total ELSE 0 END), 0) AS bovins,
                COALESCE(SUM(CASE WHEN LOWER(at2.nom_fr) LIKE '%camelin%'
                                OR  LOWER(at2.nom_fr) LIKE '%dromad%'
                                THEN ch.nombre_total ELSE 0 END), 0) AS camelins,
                COALESCE(SUM(ch.nombre_total), 0)                   AS total_all
            FROM cheptel ch
            JOIN type_animal at2 ON ch.animal_type_id = at2.id
            {_AGR_JOIN.format(tbl="ch")}
            {where}
        """
        row = db.execute(text(sql), params).mappings().first()
        
        # Use extracted function to get ovins and avoid duplication
        ovins_total = get_total_ovins(db, filters)

        sql_ruches = f"""
            SELECT COALESCE(SUM(a.nb_ruches_total), 0) AS ruches
            FROM apiculture a
            {_AGR_JOIN.format(tbl="a")}
            {where}
        """
        r_row = db.execute(text(sql_ruches), params).mappings().first()

        sql_vol = f"""
            SELECT COALESCE(SUM(av.nb_ponte + av.nb_chaire), 0) AS volailles
            FROM aviculture av
            {_AGR_JOIN.format(tbl="av")}
            {where}
        """
        v_row = db.execute(text(sql_vol), params).mappings().first()

        items = [
            KpiItem(
                key="total_ovins",
                label_fr="Total Ovins",
                label_ar="إجمالي الغنم",
                value_fr=f"{int(ovins_total):,}",
                value_ar=f"{int(ovins_total):,}",
                numeric=ovins_total,
                unit="têtes",
                unit_ar="رأس",
            ),
            KpiItem(
                key="total_bovins",
                label_fr="Total Bovins",
                label_ar="إجمالي الأبقار",
                value_fr=f"{int(row['bovins']):,}",
                value_ar=f"{int(row['bovins']):,}",
                numeric=float(row["bovins"]),
                unit="têtes",
                unit_ar="رأس",
            ),
            KpiItem(
                key="total_camelins",
                label_fr="Total Camelins",
                label_ar="إجمالي الإبل",
                value_fr=f"{int(row['camelins']):,}",
                value_ar=f"{int(row['camelins']):,}",
                numeric=float(row["camelins"]),
                unit="têtes",
                unit_ar="رأس",
            ),
            KpiItem(
                key="total_ruches",
                label_fr="Total Ruches",
                label_ar="إجمالي الخلايا",
                value_fr=f"{int(r_row['ruches']):,}",
                value_ar=f"{int(r_row['ruches']):,}",
                numeric=float(r_row["ruches"]),
                unit="ruches",
                unit_ar="خلية",
            ),
            KpiItem(
                key="total_volailles",
                label_fr="Total Volailles",
                label_ar="إجمالي الدواجن",
                value_fr=f"{int(v_row['volailles']):,}",
                value_ar=f"{int(v_row['volailles']):,}",
                numeric=float(v_row["volailles"]),
                unit="têtes",
                unit_ar="رأس",
            ),
        ]
        return KpiResponse(items=items)
    except Exception:
        return empty_kpi()


def get_by_species(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Horizontal bar — total livestock heads by animal species."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                at2.nom_fr,
                at2.nom_ar,
                COALESCE(SUM(ch.nombre_total), 0) AS total
            FROM cheptel ch
            JOIN type_animal at2 ON ch.animal_type_id = at2.id
            {_AGR_JOIN.format(tbl="ch")}
            {where}
            GROUP BY at2.id, at2.nom_fr, at2.nom_ar
            ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="têtes",
            unit_ar="رأس",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_bovins(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Grouped bar — bovin count by category (vaches, taureaux, veaux…)."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                cb.nom_fr,
                cb.nom_ar,
                COALESCE(SUM(b.nombre), 0) AS total
            FROM bovins b
            JOIN categorie_bovin cb ON b.categorie_bovin_id = cb.id
            {_AGR_JOIN.format(tbl="b")}
            {where}
            GROUP BY cb.id, cb.nom_fr, cb.nom_ar
            ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="têtes",
            unit_ar="رأس",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_aviculture(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Bar — nb_ponte vs nb_chaire per poultry type (grouped)."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                ta.nom_fr,
                ta.nom_ar,
                COALESCE(SUM(av.nb_ponte),  0) AS ponte,
                COALESCE(SUM(av.nb_chaire), 0) AS chaire
            FROM aviculture av
            JOIN type_aviculture ta ON av.type_aviculture_id = ta.id
            {_AGR_JOIN.format(tbl="av")}
            {where}
            GROUP BY ta.id, ta.nom_fr, ta.nom_ar
            ORDER BY (SUM(av.nb_ponte) + SUM(av.nb_chaire)) DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["ponte"]) for r in rows],
            data2=[float(r["chaire"]) for r in rows],
            unit="têtes",
            unit_ar="رأس",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_apiculture(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Bar — nb_ruches_total vs nb_ruches_pleine by ruche type."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                tr.nom_fr,
                tr.nom_ar,
                COALESCE(SUM(a.nb_ruches_total),  0) AS total,
                COALESCE(SUM(a.nb_ruches_pleine), 0) AS pleine
            FROM apiculture a
            JOIN type_ruche tr ON a.type_ruche_id = tr.id
            {_AGR_JOIN.format(tbl="a")}
            {where}
            GROUP BY tr.id, tr.nom_fr, tr.nom_ar
            ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()

        # alert: productivity = pleine/total < 50%
        total_r = sum(float(r["total"]) for r in rows)
        total_p = sum(float(r["pleine"]) for r in rows)
        
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            data2=[float(r["pleine"]) for r in rows],
            unit="ruches",
            unit_ar="خلية",
            alert=False,
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


