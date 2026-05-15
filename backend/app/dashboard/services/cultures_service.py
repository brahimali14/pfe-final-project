"""
services/cultures_service.py — Group 9 (AgriDash)
Business logic for GET /api/v1/dashboard/cultures/*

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


# ── shared JOIN skeleton used by every query in this service ──────────────────
_AGR_JOIN = """
    JOIN recensements  r  ON {tbl}.recensement_id  = r.id
    JOIN exploitations e  ON r.exploitation_id     = e.id
    JOIN communes     co  ON e.commune_id           = co.id
    JOIN wilayas       w  ON co.wilaya_id           = w.id
"""


def get_kpis(db: Session, filters: DashboardFilters) -> KpiResponse:
    """
    5 KPIs:
      - Total surface céréales (Ha)        type_culture names contain 'céréal'
      - Surface blé dur (Ha)
      - % semences certifiées              alert < 30%
      - Total arbres fruitiers
      - Surface maraîchage (Ha)
    """
    try:
        where, params = build_where(filters.copy())

        # --- céréales & blé dur ---
        sql_cer = f"""
            SELECT
                COALESCE(SUM(c.surface_sec + c.surface_irrigue), 0) AS total_cer,
                COALESCE(SUM(CASE WHEN LOWER(tc.nom_fr) LIKE '%blé dur%'
                                OR LOWER(tc.nom_fr) LIKE '%ble dur%'
                                THEN c.surface_sec + c.surface_irrigue ELSE 0 END), 0) AS ble_dur,
                COALESCE(SUM(CASE WHEN LOWER(tc.nom_fr) LIKE '%maraîch%'
                                OR LOWER(tc.nom_fr) LIKE '%maraich%'
                                THEN c.surface_sec + c.surface_irrigue ELSE 0 END), 0) AS maraichage
            FROM cultures c
            JOIN type_culture tc ON c.type_culture_id = tc.id
            {_AGR_JOIN.format(tbl="c")}
            {where}
        """
        cer_row = db.execute(text(sql_cer), params).mappings().first()
        total_cer = float(cer_row["total_cer"] or 0)
        ble_dur = float(cer_row["ble_dur"] or 0)
        maraichage = float(cer_row["maraichage"] or 0)

        # --- % semences certifiées ---
        sql_sem = f"""
            SELECT
                COUNT(*)                                         AS total,
                COUNT(*) FILTER (WHERE i.semences_certifiees)   AS avec_sem
            FROM intrants i
            {_AGR_JOIN.format(tbl="i")}
            {where}
        """
        sem_row = db.execute(text(sql_sem), params).mappings().first()
        sem_total = float(sem_row["total"] or 0)
        sem_avec = float(sem_row["avec_sem"] or 0)
        pct_sem = round(sem_avec / sem_total * 100, 1) if sem_total > 0 else 0.0

        # --- total arbres ---
        sql_arb = f"""
            SELECT COALESCE(SUM(a.nombre), 0) AS total_arb
            FROM arbres a
            {_AGR_JOIN.format(tbl="a")}
            {where}
        """
        arb_row = db.execute(text(sql_arb), params).mappings().first()
        total_arb = float(arb_row["total_arb"] or 0)

        items = [
            KpiItem(
                key="total_cereales_ha",
                label_fr="Surface Céréales (Ha)",
                label_ar="مساحة الحبوب (هكتار)",
                value_fr=f"{total_cer:,.0f} Ha",
                value_ar=f"{total_cer:,.0f} هكتار",
                numeric=total_cer,
                unit="Ha",
                unit_ar="هكتار",
            ),
            KpiItem(
                key="ble_dur_ha",
                label_fr="Surface Blé Dur (Ha)",
                label_ar="مساحة القمح الصلب (هكتار)",
                value_fr=f"{ble_dur:,.0f} Ha",
                value_ar=f"{ble_dur:,.0f} هكتار",
                numeric=ble_dur,
                unit="Ha",
                unit_ar="هكتار",
            ),
            KpiItem(
                key="pct_semences_certifiees",
                label_fr="% Semences Certifiées",
                label_ar="% بذور معتمدة",
                value_fr=f"{pct_sem:.1f} %",
                value_ar=f"{pct_sem:.1f} ٪",
                numeric=pct_sem,
                alert=False,
                unit="%",
                unit_ar="٪",
            ),
            KpiItem(
                key="total_arbres_fruitiers",
                label_fr="Total Arbres Fruitiers",
                label_ar="إجمالي الأشجار المثمرة",
                value_fr=f"{int(total_arb):,}",
                value_ar=f"{int(total_arb):,}",
                numeric=total_arb,
                unit="arbres",
                unit_ar="شجرة",
            ),
            KpiItem(
                key="maraichage_ha",
                label_fr="Surface Maraîchage (Ha)",
                label_ar="مساحة الخضروات (هكتار)",
                value_fr=f"{maraichage:,.0f} Ha",
                value_ar=f"{maraichage:,.0f} هكتار",
                numeric=maraichage,
                unit="Ha",
                unit_ar="هكتار",
            ),
        ]
        return KpiResponse(items=items)
    except Exception as exc:
        return empty_kpi()


def get_by_category(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Grouped bar — surface_sec vs surface_irrigue by culture category (type_culture)."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                tc.nom_fr,
                tc.nom_ar,
                COALESCE(SUM(c.surface_sec),     0) AS sec,
                COALESCE(SUM(c.surface_irrigue), 0) AS irr
            FROM cultures c
            JOIN type_culture tc ON c.type_culture_id = tc.id
            {_AGR_JOIN.format(tbl="c")}
            {where}
            GROUP BY tc.id, tc.nom_fr, tc.nom_ar
            ORDER BY (SUM(c.surface_sec) + SUM(c.surface_irrigue)) DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["sec"]) for r in rows],
            data2=[float(r["irr"]) for r in rows],
            unit="Ha",
            unit_ar="هكتار",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_top10(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Horizontal bar — top 10 culture types by total surface (sec + irrigué)."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                tc.nom_fr,
                tc.nom_ar,
                COALESCE(SUM(c.surface_sec + c.surface_irrigue), 0) AS total
            FROM cultures c
            JOIN type_culture tc ON c.type_culture_id = tc.id
            {_AGR_JOIN.format(tbl="c")}
            {where}
            GROUP BY tc.id, tc.nom_fr, tc.nom_ar
            ORDER BY total DESC
            LIMIT 10
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="Ha",
            unit_ar="هكتار",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_arbres(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Doughnut — tree species distribution by nombre."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                ta.nom_fr,
                ta.nom_ar,
                COALESCE(SUM(a.nombre), 0) AS total
            FROM arbres a
            JOIN type_arbre ta ON a.type_arbre_id = ta.id
            {_AGR_JOIN.format(tbl="a")}
            {where}
            GROUP BY ta.id, ta.nom_fr, ta.nom_ar
            ORDER BY total DESC
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["total"]) for r in rows],
            unit="arbres",
            unit_ar="شجرة",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_intrants(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Horizontal bar — % exploitations using each boolean intrant type."""
    try:
        where, params = build_where(filters.copy())

        # NOTE: columns verified against live DB schema
        # Real cols: semences_certifiees, engrais_azotes, engrais_phosphates,
        #            engrais_mineraux, fumier_organique, produits_phytosanitaires
        sql = f"""
            SELECT
                COUNT(*)                                              AS total,
                COUNT(*) FILTER (WHERE i.semences_certifiees)        AS sem,
                COUNT(*) FILTER (WHERE i.engrais_azotes)             AS az,
                COUNT(*) FILTER (WHERE i.engrais_phosphates)         AS phos,
                COUNT(*) FILTER (WHERE i.engrais_mineraux)           AS min_e,
                COUNT(*) FILTER (WHERE i.fumier_organique)           AS org,
                COUNT(*) FILTER (WHERE i.produits_phytosanitaires)   AS phyto
            FROM intrants i
            {_AGR_JOIN.format(tbl="i")}
            {where}
        """
        row = db.execute(text(sql), params).mappings().first()
        total = float(row["total"] or 1)  # avoid div/0

        LABELS = [
            ("Semences certifiées",      "بذور معتمدة",          "sem"),
            ("Engrais azotés",           "أسمدة آزوتية",         "az"),
            ("Engrais phosphatés",       "أسمدة فوسفاتية",       "phos"),
            ("Engrais minéraux",         "أسمدة معدنية",          "min_e"),
            ("Fumier / organique",       "سماد عضوي",             "org"),
            ("Produits phytosanitaires", "مبيدات نباتية",         "phyto"),
        ]
        labels, labels_ar, data = [], [], []
        for fr, ar, key in LABELS:
            labels.append(fr)
            labels_ar.append(ar)
            data.append(round(float(row[key] or 0) / total * 100, 1))

        return ChartResponse(
            labels=labels,
            labels_ar=labels_ar,
            data=data,
            unit="%",
            unit_ar="٪",
            meta={"total_exploitations": int(total)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_cereales_wilayas(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Horizontal bar — total cereal surface (Ha) per wilaya. Tiaret dominates."""
    try:
        where, params = build_where(filters.copy())

        # type_culture table has no 'categorie' column — filter cereals by name
        sql = f"""
            SELECT
                w.nom_fr,
                w.nom_ar,
                COALESCE(SUM(c.surface_sec + c.surface_irrigue), 0) AS sau
            FROM cultures c
            JOIN type_culture tc ON c.type_culture_id = tc.id
            {_AGR_JOIN.format(tbl="c")}
            {where}
            {"AND" if where else "WHERE"} (
                LOWER(tc.nom_fr) LIKE '%blé%'
                OR LOWER(tc.nom_fr) LIKE '%ble%'
                OR LOWER(tc.nom_fr) LIKE '%orge%'
                OR LOWER(tc.nom_fr) LIKE '%avoine%'
                OR LOWER(tc.nom_fr) LIKE '%seigle%'
                OR LOWER(tc.nom_fr) LIKE '%maïs%'
                OR LOWER(tc.nom_fr) LIKE '%mais%'
                OR LOWER(tc.nom_fr) LIKE '%céréal%'
                OR LOWER(tc.nom_fr) LIKE '%cereal%'
            )
            GROUP BY w.nom_fr, w.nom_ar
            ORDER BY sau DESC
            LIMIT 15
        """
        rows = db.execute(text(sql), params).mappings().all()

        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["sau"]) for r in rows],
            unit="Ha",
            unit_ar="هكتار",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))


def get_irrigue_sec(db: Session, filters: DashboardFilters) -> ChartResponse:
    """Stacked bar — irrigué vs sec surface per culture type (top 10 by total)."""
    try:
        where, params = build_where(filters.copy())

        sql = f"""
            SELECT
                tc.nom_fr,
                tc.nom_ar,
                COALESCE(SUM(c.surface_sec),     0) AS sec,
                COALESCE(SUM(c.surface_irrigue), 0) AS irr
            FROM cultures c
            JOIN type_culture tc ON c.type_culture_id = tc.id
            {_AGR_JOIN.format(tbl="c")}
            {where}
            GROUP BY tc.id, tc.nom_fr, tc.nom_ar
            ORDER BY (SUM(c.surface_sec) + SUM(c.surface_irrigue)) DESC
            LIMIT 10
        """
        rows = db.execute(text(sql), params).mappings().all()
        return ChartResponse(
            labels=[r["nom_fr"] for r in rows],
            labels_ar=[r["nom_ar"] for r in rows],
            data=[float(r["sec"]) for r in rows],
            data2=[float(r["irr"]) for r in rows],
            unit="Ha",
            unit_ar="هكتار",
            meta={"count": len(rows)},
        )
    except Exception as exc:
        return empty_chart(str(exc))
