#!/usr/bin/env python3
"""
seed_data.py — Idempotent seed script for the agricultural census platform.

Architecture: RBAC + Territory + Campaign + Workflow

Steps:
  1. Validate geography (commune → wilaya FK integrity)
  2. Clean all operational data (preserve reference/geography tables)
  3. Create users with territory assignments and permissions
  4. Create two campaigns (national 2024, restricted zone 2026)
  5. Generate 200 exploitants/exploitations + blocks + recensements + workflow
  6. Validate data integrity (RBAC, territory, campaign scope, workflow)

Idempotent: safe to run multiple times — always cleans first then regenerates.

Usage:
    python seed_data.py
    python seed_data.py --exploitants 200 --seed 42
    python seed_data.py --clean-only
    python seed_data.py --db-url postgresql+psycopg2://user:pass@host/db
"""

import argparse0
import os
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path

# Ensure Python I/O uses UTF-8 regardless of the Windows console locale.
# This must happen before any other imports that may print to stdout.
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from faker import Faker
from sqlalchemy import MetaData, Table, create_engine, delete, func, select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.engine import Connection

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def _load_db_url_from_env() -> str:
    """Read DATABASE_URL from the .env file in the same directory, falling back to default."""
    default = "postgresql+psycopg2://postgres:admin@localhost:5432/recensement_agricole"
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("DATABASE_URL="):
                value = line[len("DATABASE_URL="):].strip()
                # Convert postgres:// to postgresql+psycopg2:// if needed
                if value.startswith("postgres://"):
                    value = "postgresql+psycopg2://" + value[len("postgres://"):]
                elif value.startswith("postgresql://") and "+psycopg2" not in value:
                    value = value.replace("postgresql://", "postgresql+psycopg2://", 1)
                return value
    return os.getenv("DATABASE_URL", default)


DEFAULT_DB_URL = _load_db_url_from_env()
SEED_EMAIL_DOMAIN = "agri.dz"
DEFAULT_PASSWORD = os.getenv("SEED_DEFAULT_PASSWORD")
if not DEFAULT_PASSWORD:
    raise RuntimeError("SEED_DEFAULT_PASSWORD environment variable not set. Add it to backend/.env")

# Five wilayas used for the seed dataset
SEED_WILAYA_CODES = ["09", "16", "19", "25", "42"]

NORTH_WILAYA_CODES = {
    "02", "06", "09", "15", "16", "21", "22", "23", "24", "25", "27", "31", "35", "36", "42", "43"
}
PLATEAUX_WILAYA_CODES = {
    "03", "05", "07", "10", "12", "14", "17", "28", "34", "38", "40", "41", "44"
}
SAHARA_WILAYA_CODES = {
    "01", "11", "30", "33", "37", "39", "47", "49", "50", "51", "52", "53", "54", "55", "56", "57", "58"
}

# Campaign 2026 is restricted to these wilayas
CAMPAGNE_2026_WILAYAS = ["09", "42", "19", "25"]




def log(msg: str) -> None:
    print(f"  {msg}", flush=True)


# ---------------------------------------------------------------------------
# Table reflection
# ---------------------------------------------------------------------------

def reflect_tables(conn: Connection) -> dict[str, Table]:
    metadata = MetaData()

    # Required tables — script will abort if any is missing
    required = [
        # Auth
        "roles", "users", "user_roles", "user_sessions", "password_reset_tokens",
        # Territory (new architecture)
        "user_territories", "user_permissions", "campagne_territories",
        # Geography — PRESERVED (never deleted)
        "wilayas", "communes",
        # Business operational
        "exploitants", "exploitations", "blocks",
        "recensement_campagne", "recensements",
        "dossier_workflow_transitions",
        # Census detail tables
        "superficies", "cultures", "arbres", "cheptel", "bovins",
        "aviculture", "apiculture", "batiments", "materiels",
        "main_oeuvre", "menage_agricole", "ouvrages_eau", "irrigation",
        "financements", "credit_bancaire", "soutien_public",
        "organisations_agricoles", "ecoulements_produits", "marches_produits",
        "etablissements_proximite",
        # Reference — PRESERVED
        "recensement_status",
        "sexe", "niveau_instruction", "formation_agricole", "type_assurance",
        "nature_exploitant", "statut_juridique", "type_activite", "type_telephone",
        "mode_exploitation", "statut_terre", "type_superficie",
        "type_culture", "type_arbre", "type_animal",
        "categorie_bovin", "type_aviculture", "type_ruche",
        "type_batiment", "type_materiel", "type_travail", "type_temps_travail",
        "type_ouvrage_eau", "mode_irrigation",
        "type_financement", "type_credit_bancaire", "type_soutien_public",
        "type_organisation_agricole", "type_ecoulement", "type_marche",
    ]

    # Optional tables — silently skipped if absent
    optional = [
        "assurances_agricoles", "audit_log", "data_anomaly",
        "user_login_attempts", "type_assurance_agricole",
        "intrants",
    ]

    tables: dict[str, Table] = {}
    for name in required:
        try:
            tables[name] = Table(name, metadata, autoload_with=conn)
        except Exception as exc:
            log(f"WARNING: required table '{name}' not found: {exc}")

    for name in optional:
        try:
            tables[name] = Table(name, metadata, autoload_with=conn)
        except Exception:
            pass  # optional — skip silently

    return tables


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def fetch_ids(conn: Connection, table: Table) -> list[int]:
    return list(conn.execute(select(table.c.id)).scalars())


def fetch_named_ids(conn: Connection, table: Table) -> dict[str, int]:
    out: dict[str, int] = {}
    if "nom_fr" not in table.c:
        return out
    for row in conn.execute(select(table.c.id, table.c.nom_fr)).all():
        if row.nom_fr:
            out[str(row.nom_fr).strip().lower()] = row.id
    return out


def pick_weighted(options: list[int], weights: list[float]) -> int:
    return random.choices(options, weights=weights, k=1)[0]


def match_ids_by_keywords(name_to_id: dict[str, int], keywords: list[str]) -> list[int]:
    ids: list[int] = []
    seen: set[int] = set()
    for name, item_id in name_to_id.items():
        if any(kw in name for kw in keywords) and item_id not in seen:
            ids.append(item_id)
            seen.add(item_id)
    return ids


def weighted_unique_pick(
    all_ids: list[int], preferred_ids: list[int], k: int, preferred_weight: float = 5.0
) -> list[int]:
    if not all_ids:
        return []
    pool = list(dict.fromkeys(all_ids))
    preferred_set = set(preferred_ids)
    picked: list[int] = []
    while pool and len(picked) < min(k, len(pool)):
        weights = [preferred_weight if i in preferred_set else 1.0 for i in pool]
        chosen = pick_weighted(pool, weights)
        picked.append(chosen)
        pool.remove(chosen)
    return picked


def get_zone(wilaya_code: str | None) -> str:
    if not wilaya_code:
        return "plateaux"
    code = str(wilaya_code).zfill(2)
    if code in NORTH_WILAYA_CODES:
        return "north"
    if code in SAHARA_WILAYA_CODES:
        return "sahara"
    return "plateaux"


def random_algeria_point() -> tuple[float, float]:
    return round(random.uniform(19.0, 37.2), 6), round(random.uniform(-8.8, 11.9), 6)


def get_point_in_commune(conn: Connection, commune_id: int) -> tuple[float, float]:
    row = conn.execute(
        text("""
            SELECT ST_X(pt.geom) AS lng, ST_Y(pt.geom) AS lat
            FROM (
                SELECT COALESCE(
                    (SELECT (ST_Dump(ST_GeneratePoints(c.geom, 1))).geom),
                    ST_PointOnSurface(c.geom)
                ) AS geom
                FROM communes c WHERE c.id = :cid
            ) pt
        """),
        {"cid": commune_id},
    ).first()
    if not row or row.lng is None or row.lat is None:
        return random_algeria_point()
    return float(row.lat), float(row.lng)


def split_surface(total: float, n: int, mn: float, mx: float) -> list[float]:
    """Split *total* into *n* parts, each between *mn* and *mx*.

    Guarantees sum(result) <= total (never exceeds, to satisfy DB triggers).
    """
    total = max(total, mn * n)
    weights = [random.uniform(0.6, 1.4) for _ in range(n)]
    w_sum = sum(weights)
    parcels = [round(min(max((w / w_sum) * total, mn), mx), 2) for w in weights]
    diff = round(total - sum(parcels), 2)
    safety = 0
    while abs(diff) >= 0.01 and safety < 10000:
        idx = random.randrange(n)
        step = 0.01 if diff > 0 else -0.01
        nv = round(parcels[idx] + step, 2)
        if mn <= nv <= mx:
            parcels[idx] = nv
            diff = round(diff - step, 2)
        safety += 1
    # Final safety clamp: ensure sum never exceeds original total (rounding drift guard)
    actual_total = round(sum(parcels), 2)
    cap = round(total, 2)
    if actual_total > cap and parcels:
        parcels[-1] = round(parcels[-1] - (actual_total - cap), 2)
        parcels[-1] = max(parcels[-1], mn)
    return parcels


def upsert_pk(conn: Connection, table: Table, rows: list[dict], pk_cols: list[str]) -> None:
    if not rows:
        return
    stmt = pg_insert(table).values(rows)
    update_cols = {
        c.name: getattr(stmt.excluded, c.name)
        for c in table.columns
        if c.name not in pk_cols
    }
    pk_els = [getattr(table.c, c) for c in pk_cols]
    if update_cols:
        conn.execute(stmt.on_conflict_do_update(index_elements=pk_els, set_=update_cols))
    else:
        conn.execute(stmt.on_conflict_do_nothing(index_elements=pk_els))


# ---------------------------------------------------------------------------
# STEP 1 — Validate geography
# ---------------------------------------------------------------------------

def validate_geography(conn: Connection, tables: dict[str, Table]) -> None:
    """
    Check commune → wilaya FK integrity and report distribution.
    IMPORTANT: This script does not fix the data — it only reports issues.
    To fix bad commune→wilaya links, re-run the GeoJSON import pipeline
    (database/schemas/17-IMPORT_COMMUNES_FROM_GEOJSON.sql).
    """
    log("=== STEP 1: Geography validation ===")
    wilayas = tables["wilayas"]
    communes = tables["communes"]

    total_w = conn.execute(select(func.count(wilayas.c.id))).scalar_one()
    total_c = conn.execute(select(func.count(communes.c.id))).scalar_one()
    log(f"Wilayas in DB: {total_w} (expected 58)")
    log(f"Communes in DB: {total_c} (expected ~1541)")

    if total_w == 0:
        raise RuntimeError("No wilayas found. Run migrations and import geography first.")
    if total_c == 0:
        raise RuntimeError("No communes found. Run migrations and import geography first.")

    # Orphaned communes (NULL wilaya_id)
    null_c = conn.execute(
        select(func.count(communes.c.id)).where(communes.c.wilaya_id.is_(None))
    ).scalar_one()
    if null_c:
        log(f"  ⚠  {null_c} communes have NULL wilaya_id (run GeoJSON import to fix)")

    # Invalid FK references
    orphan_c = conn.execute(text("""
        SELECT COUNT(*) FROM communes c
        WHERE NOT EXISTS (SELECT 1 FROM wilayas w WHERE w.id = c.wilaya_id)
    """)).scalar_one()
    if orphan_c:
        log(f"  ⚠  {orphan_c} communes reference non-existent wilaya_id")

    # Distribution for seed wilayas
    log("Commune distribution for seed wilayas:")
    for code in SEED_WILAYA_CODES:
        row = conn.execute(text("""
            SELECT w.nom_fr, COUNT(c.id) AS nb
            FROM wilayas w
            LEFT JOIN communes c ON c.wilaya_id = w.id
            WHERE w.code = :code
            GROUP BY w.nom_fr
        """), {"code": code}).first()
        if row:
            status = "✅" if row.nb > 0 else "❌"
            log(f"  {status} Wilaya {code} ({row.nom_fr}): {row.nb} communes")
        else:
            log(f"  ❌ Wilaya {code}: NOT FOUND in DB")

    # Sample check: show 3 communes from each seed wilaya
    log("Sample commune→wilaya spot-check:")
    for code in ["09", "19"]:
        rows = conn.execute(text("""
            SELECT c.nom_fr, w.nom_fr AS wilaya_nom, w.code
            FROM communes c
            JOIN wilayas w ON w.id = c.wilaya_id
            WHERE w.code = :code
            ORDER BY c.nom_fr
            LIMIT 3
        """), {"code": code}).all()
        for r in rows:
            log(f"  Commune '{r.nom_fr}' → Wilaya '{r.wilaya_nom}' ({r.code})")

    if null_c == 0 and orphan_c == 0:
        log("Geography FK integrity: ✅ OK")


# ---------------------------------------------------------------------------
# STEP 2 — Clean operational data
# ---------------------------------------------------------------------------

def clean_operational_data(conn: Connection, tables: dict[str, Table]) -> None:
    """
    Delete all operational data.
    Deletion order respects FK constraints (children before parents).
    Reference tables (wilayas, communes, type_*, recensement_status, roles) are NEVER touched.
    """
    log("=== STEP 2: Cleaning operational data ===")

    ordered = [
        # Census detail leaf tables
        "etablissements_proximite",
        "marches_produits", "ecoulements_produits", "organisations_agricoles",
        "soutien_public", "credit_bancaire", "financements",
        "irrigation", "ouvrages_eau",
        "menage_agricole", "main_oeuvre", "materiels", "batiments",
        "apiculture", "aviculture", "bovins", "cheptel",
        "arbres", "cultures", "superficies",
        "assurances_agricoles",
        # Intrants (FK → recensements — must precede recensements)
        "intrants",
        # Workflow
        "dossier_workflow_transitions",
        # Recensements
        "recensements",
        # Campaigns
        "campagne_territories",
        "recensement_campagne",
        # Exploitations
        "blocks",
        "exploitations",
        "exploitants",
        # User/territory/permission
        "user_permissions",
        "user_territories",
        # Auth sessions/tokens
        "password_reset_tokens",
        "user_sessions",
        "user_roles",
        # Users
        "users",
        # Monitoring/audit
        "audit_log",
        "data_anomaly",
        "user_login_attempts",
    ]

    total_deleted = 0
    for tname in ordered:
        if tname not in tables:
            continue
        try:
            # Use a savepoint so a failure on one table doesn't abort the whole transaction
            with conn.begin_nested():
                n = conn.execute(delete(tables[tname])).rowcount
                if n:
                    log(f"  Deleted {n:>6} rows from {tname}")
                    total_deleted += n
        except Exception as exc:
            log(f"  WARNING: could not delete from {tname}: {exc}")

    log(f"Total rows deleted: {total_deleted}")


# ---------------------------------------------------------------------------
# STEP 3 — Users + territories + permissions
# ---------------------------------------------------------------------------

def create_users_and_territories(
    conn: Connection,
    tables: dict[str, Table],
    faker: Faker,
) -> tuple[dict[str, int], dict[str, list[int]], dict[str, int]]:
    """
    Create 1 admin + 2 supervisors + 4 controleurs + 10 agents.
    Assign wilaya territories to supervisors/controleurs, commune territories to agents.

    Returns:
        email_to_id          : email → user_id
        agent_commune_map    : agent_email → [commune_id, ...]
        controleur_by_wilaya : wilaya_code → controleur_user_id
    """
    log("=== STEP 3: Creating users + territories + permissions ===")

    try:
        from passlib.hash import pbkdf2_sha256  # type: ignore
    except ImportError as exc:
        raise RuntimeError("passlib required: pip install passlib[bcrypt]") from exc

    users = tables["users"]
    user_roles = tables["user_roles"]
    roles = tables["roles"]
    user_territories = tables["user_territories"]
    user_permissions = tables["user_permissions"]
    wilayas = tables["wilayas"]
    communes = tables["communes"]

    def hp(pwd: str) -> str:
        return pbkdf2_sha256.hash(pwd)

    # Fetch role IDs
    role_ids: dict[str, int] = {}
    for rname in ("admin", "supervisor", "controleur", "agent"):
        rid = conn.execute(
            select(roles.c.id).where(roles.c.name == rname)
        ).scalar_one_or_none()
        if rid is None:
            raise RuntimeError(f"Role '{rname}' not found. Run migrations first.")
        role_ids[rname] = rid

    # Fetch wilaya IDs for the seed wilayas
    w_rows = conn.execute(
        select(wilayas.c.id, wilayas.c.code, wilayas.c.nom_fr)
        .where(wilayas.c.code.in_(SEED_WILAYA_CODES))
    ).all()
    wilaya_by_code: dict[str, dict] = {
        str(r.code).zfill(2): {"id": r.id, "nom_fr": r.nom_fr} for r in w_rows
    }
    missing_w = set(SEED_WILAYA_CODES) - set(wilaya_by_code.keys())
    if missing_w:
        raise RuntimeError(f"Wilayas not found in DB: {missing_w}. Import geography first.")

    # Fetch commune IDs per wilaya (up to 30 communes each)
    communes_by_wilaya: dict[str, list[int]] = {}
    for code, wdata in wilaya_by_code.items():
        cids = list(conn.execute(
            select(communes.c.id)
            .where(communes.c.wilaya_id == wdata["id"])
            .limit(30)
        ).scalars())
        if len(cids) < 2:
            raise RuntimeError(
                f"Wilaya {code} ({wdata['nom_fr']}) has only {len(cids)} communes. "
                "Re-run GeoJSON import."
            )
        communes_by_wilaya[code] = cids

    # ── User definitions ────────────────────────────────────────────────────
    # Format: (email, nom_fr, prenom_fr, nom_ar, prenom_ar, tel, role, territories, permissions)
    # territories: list of {"scope":"wilaya","code":"09"} or {"scope":"commune","id":cid}

    def _wt(code: str) -> dict:
        """Wilaya territory entry."""
        return {"scope": "wilaya", "code": code}

    def _ct(cids: list[int]) -> list[dict]:
        """Commune territory entries."""
        return [{"scope": "commune", "id": c} for c in cids]

    user_specs: list[dict] = [
        # ── Admin (national — no territory needed) ──────────────────────────
        dict(
            email=f"admin@{SEED_EMAIL_DOMAIN}",
            nom_fr="Ben Ali", prenom_fr="Karim",
            nom_ar="بن علي", prenom_ar="كريم",
            tel="0559000001", role="admin",
            territories=[],
            permissions={"can_export": True, "can_view_statistics": True},
        ),
        # ── Supervisors (wilaya scope) ───────────────────────────────────────
        dict(
            email=f"supervisor.nord@{SEED_EMAIL_DOMAIN}",
            nom_fr="Chabane", prenom_fr="Salim",
            nom_ar="شبان", prenom_ar="سليم",
            tel="0559000002", role="supervisor",
            territories=[_wt("09"), _wt("16"), _wt("42")],
            permissions={"can_export": True, "can_view_statistics": True},
        ),
        dict(
            email=f"supervisor.est@{SEED_EMAIL_DOMAIN}",
            nom_fr="Merzoug", prenom_fr="Farid",
            nom_ar="مرزوق", prenom_ar="فريد",
            tel="0559000003", role="supervisor",
            territories=[_wt("19"), _wt("25")],
            permissions={"can_export": True, "can_view_statistics": True},
        ),
        # ── Controleurs (one wilaya each) ───────────────────────────────────
        dict(
            email=f"controleur.blida@{SEED_EMAIL_DOMAIN}",
            nom_fr="Bensaid", prenom_fr="Omar",
            nom_ar="بن سعيد", prenom_ar="عمر",
            tel="0559000010", role="controleur",
            territories=[_wt("09")],
            permissions={"can_view_statistics": True},
        ),
        dict(
            email=f"controleur.tipaza@{SEED_EMAIL_DOMAIN}",
            nom_fr="Rachedi", prenom_fr="Youcef",
            nom_ar="راشدي", prenom_ar="يوسف",
            tel="0559000011", role="controleur",
            territories=[_wt("42")],
            permissions={"can_view_statistics": True},
        ),
        dict(
            email=f"controleur.setif@{SEED_EMAIL_DOMAIN}",
            nom_fr="Hamdi", prenom_fr="Bilal",
            nom_ar="حمدي", prenom_ar="بلال",
            tel="0559000012", role="controleur",
            territories=[_wt("19")],
            permissions={"can_view_statistics": True},
        ),
        dict(
            email=f"controleur.constantine@{SEED_EMAIL_DOMAIN}",
            nom_fr="Benaissa", prenom_fr="Ramzi",
            nom_ar="بن عيسى", prenom_ar="رمزي",
            tel="0559000013", role="controleur",
            territories=[_wt("25")],
            permissions={},
        ),
    ]

    # ── Agents: 3 in Blida, 2 in Tipaza, 3 in Sétif, 2 in Constantine ──────
    agent_config = [
        ("Hadj",      "Mohamed",    "09", 3, "0559000020"),
        ("Ziani",     "Rachid",     "09", 2, "0559000021"),
        ("Khelifa",   "Ammar",      "09", 2, "0559000022"),
        ("Oukil",     "Nadia",      "42", 3, "0559000023"),
        ("Boucherit", "Sadia",      "42", 2, "0559000024"),
        ("Mansouri",  "Hocine",     "19", 3, "0559000025"),
        ("Lounici",   "Djamel",     "19", 2, "0559000026"),
        ("Tahar",     "Kheira",     "19", 2, "0559000027"),
        ("Saidi",     "Noureddine", "25", 3, "0559000028"),
        ("Benali",    "Hanane",     "25", 2, "0559000029"),
    ]

    for i, (nom, prenom, w_code, nb_c, tel) in enumerate(agent_config, 1):
        avail = communes_by_wilaya.get(w_code, [])
        chosen_cids = random.sample(avail, k=min(nb_c, len(avail)))
        user_specs.append(dict(
            email=f"agent{i:02d}@{SEED_EMAIL_DOMAIN}",
            nom_fr=nom, prenom_fr=prenom,
            nom_ar=None, prenom_ar=None,
            tel=tel, role="agent",
            territories=_ct(chosen_cids),
            permissions={"max_dossiers_per_day": 20},
        ))

    # ── Insert users ─────────────────────────────────────────────────────────
    user_rows = [
        {
            "nom_fr": u["nom_fr"], "nom_ar": u.get("nom_ar"),
            "prenom_fr": u["prenom_fr"], "prenom_ar": u.get("prenom_ar"),
            "email": u["email"],
            "password_hash": hp(DEFAULT_PASSWORD),
            "tel": u.get("tel"), "status": True,
        }
        for u in user_specs
    ]
    conn.execute(
        pg_insert(users).values(user_rows)
        .on_conflict_do_update(
            index_elements=[users.c.email],
            set_={"password_hash": pg_insert(users).excluded.password_hash, "status": True},
        )
    )

    email_to_id: dict[str, int] = dict(conn.execute(select(users.c.email, users.c.id)).all())

    # ── Roles ─────────────────────────────────────────────────────────────────
    role_rows = [
        {"user_id": email_to_id[u["email"]], "role_id": role_ids[u["role"]]}
        for u in user_specs
        if u["email"] in email_to_id
    ]
    if role_rows:
        conn.execute(
            pg_insert(user_roles).values(role_rows)
            .on_conflict_do_nothing(index_elements=[user_roles.c.user_id, user_roles.c.role_id])
        )

    # ── Territory assignments ─────────────────────────────────────────────────
    terr_rows = []
    for u in user_specs:
        uid = email_to_id.get(u["email"])
        if not uid or not u["territories"]:
            continue
        for t in u["territories"]:
            if t["scope"] == "wilaya":
                code = str(t["code"]).zfill(2)
                terr_rows.append({
                    "user_id": uid,
                    "scope_type": "wilaya",
                    "wilaya_id": wilaya_by_code[code]["id"],
                    "commune_id": None,
                })
            elif t["scope"] == "commune":
                terr_rows.append({
                    "user_id": uid,
                    "scope_type": "commune",
                    "wilaya_id": None,
                    "commune_id": t["id"],
                })

    if terr_rows:
        conn.execute(pg_insert(user_territories).values(terr_rows))

    # ── Permissions ───────────────────────────────────────────────────────────
    perm_rows = []
    for u in user_specs:
        perms = u.get("permissions", {})
        if not perms:
            continue
        uid = email_to_id.get(u["email"])
        if not uid:
            continue
        perm_rows.append({
            "user_id": uid,
            "can_export": perms.get("can_export", False),
            "can_view_statistics": perms.get("can_view_statistics", False),
            "max_dossiers_per_day": perms.get("max_dossiers_per_day", None),
            "campaign_ids": None,
        })
    if perm_rows:
        conn.execute(
            pg_insert(user_permissions).values(perm_rows)
            .on_conflict_do_nothing(index_elements=[user_permissions.c.user_id])
        )

    log(f"Users created: {len(user_specs)} (1 admin, 2 supervisors, 4 controleurs, 10 agents)")
    log(f"Territory rows: {len(terr_rows)}")
    log(f"Permission rows: {len(perm_rows)}")
    log(f"Password (all users): {DEFAULT_PASSWORD}")

    # Build return maps
    agent_commune_map: dict[str, list[int]] = {
        u["email"]: [t["id"] for t in u["territories"] if t["scope"] == "commune"]
        for u in user_specs
        if u["role"] == "agent"
    }
    controleur_by_wilaya: dict[str, int] = {
        "09": email_to_id.get(f"controleur.blida@{SEED_EMAIL_DOMAIN}"),
        "42": email_to_id.get(f"controleur.tipaza@{SEED_EMAIL_DOMAIN}"),
        "19": email_to_id.get(f"controleur.setif@{SEED_EMAIL_DOMAIN}"),
        "25": email_to_id.get(f"controleur.constantine@{SEED_EMAIL_DOMAIN}"),
    }

    return email_to_id, agent_commune_map, controleur_by_wilaya


# ---------------------------------------------------------------------------
# STEP 4 — Campaigns
# ---------------------------------------------------------------------------

def create_campaigns(
    conn: Connection,
    tables: dict[str, Table],
    admin_user_id: int,
    wilaya_id_by_code: dict[str, int],
) -> dict[str, int]:
    """
    Create two campaigns:
    - 2024: national (no campagne_territories → visible to everyone)
    - 2026: restricted to Blida/Tipaza/Sétif/Constantine
    Returns: {"2024": id, "2026": id}
    """
    log("=== STEP 4: Creating campaigns ===")
    campagnes = tables["recensement_campagne"]
    camp_territories = tables["campagne_territories"]

    campaign_defs = [
        {
            "nom_fr": "Recensement Agricole National 2024",
            "nom_ar": "الإحصاء الفلاحي الوطني 2024",
            "annee": 2024,
            "date_debut": date(2024, 1, 15),
            "date_fin": date(2024, 12, 15),
            "statut": "cloturee",
            "description_fr": "Campagne nationale de recensement agricole — clôturée",
            "created_by_user_id": admin_user_id,
            "wilaya_codes": [],  # National — no restrictions
        },
        {
            "nom_fr": "Recensement Zone Nord-Est 2026",
            "nom_ar": "إحصاء منطقة الشمال الشرقي 2026",
            "annee": 2026,
            "date_debut": date(2026, 1, 1),
            "date_fin": date(2026, 12, 31),
            "statut": "active",
            "description_fr": "Campagne ciblée: wilayas Blida, Tipaza, Sétif, Constantine",
            "created_by_user_id": admin_user_id,
            "wilaya_codes": CAMPAGNE_2026_WILAYAS,
        },
    ]

    campaign_ids: dict[str, int] = {}
    for camp in campaign_defs:
        wcodes = camp.pop("wilaya_codes")
        stmt = pg_insert(campagnes).values(camp)
        conn.execute(
            stmt.on_conflict_do_update(
                index_elements=[campagnes.c.annee],
                set_={
                    "nom_fr": stmt.excluded.nom_fr,
                    "statut": stmt.excluded.statut,
                    "date_debut": stmt.excluded.date_debut,
                    "date_fin": stmt.excluded.date_fin,
                },
            )
        )
        cid = conn.execute(
            select(campagnes.c.id).where(campagnes.c.annee == camp["annee"])
        ).scalar_one()
        campaign_ids[str(camp["annee"])] = cid

        for wcode in wcodes:
            wid = wilaya_id_by_code.get(wcode)
            if wid:
                conn.execute(
                    pg_insert(camp_territories)
                    .values({"campagne_id": cid, "wilaya_id": wid})
                    .on_conflict_do_nothing()
                )

        scope = "national" if not wcodes else f"restricted → {wcodes}"
        log(f"  Campaign {camp['annee']} ({camp['statut']}): {scope}")

    return campaign_ids


# ---------------------------------------------------------------------------
# STEP 5a — Exploitants + exploitations (territory-aware)
# ---------------------------------------------------------------------------

def create_exploitants_and_exploitations(
    conn: Connection,
    tables: dict[str, Table],
    faker: Faker,
    agent_commune_map: dict[str, list[int]],
    admin_user_id: int,
    count: int = 200,
) -> list[dict]:
    """
    Create `count` exploitants, each paired with one exploitation in an agent's commune.
    Returns list of {exploitant_id, exploitation_id, commune_id, agent_email}.
    """
    log(f"=== STEP 5a: Creating {count} exploitants + exploitations ===")

    exploitants = tables["exploitants"]
    exploitations = tables["exploitations"]

    # Reference IDs
    sexe_ids = fetch_ids(conn, tables["sexe"])
    niv_ids = fetch_ids(conn, tables["niveau_instruction"])
    form_ids = fetch_ids(conn, tables["formation_agricole"])
    ass_ids = fetch_ids(conn, tables["type_assurance"])
    nat_ids = fetch_ids(conn, tables["nature_exploitant"])
    statut_ids = fetch_ids(conn, tables["statut_juridique"])
    activite_ids = fetch_ids(conn, tables["type_activite"])
    tel_ids = fetch_ids(conn, tables["type_telephone"])

    for name, lst in [("sexe", sexe_ids), ("niveau_instruction", niv_ids),
                      ("statut_juridique", statut_ids), ("type_activite", activite_ids)]:
        if not lst:
            raise RuntimeError(f"Reference table '{name}' is empty. Seed reference data first.")

    agents = [(email, cids) for email, cids in agent_commune_map.items() if cids]
    if not agents:
        raise RuntimeError("No agent commune assignments found.")

    results = []
    for i in range(1, count + 1):
        agent_email, commune_ids = agents[(i - 1) % len(agents)]
        commune_id = random.choice(commune_ids)

        # Insert exploitant
        exp_row = {
            "nom_fr": faker.last_name(),
            "nom_ar": None,
            "prenom_fr": faker.first_name(),
            "prenom_ar": None,
            "sexe_id": random.choice(sexe_ids),
            "date_naissance": faker.date_of_birth(minimum_age=22, maximum_age=72),
            "nin": f"1{i:014d}",
            "nis": f"2{i:014d}",
            "telephone": faker.phone_number()[:30],
            "email": f"exploitant.{i:03d}@{SEED_EMAIL_DOMAIN}",
            "adresse_fr": faker.address()[:200],
            "adresse_ar": None,
            "niveau_instruction_id": random.choice(niv_ids),
            "formation_agricole_id": random.choice(form_ids) if form_ids else None,
            "inscrit_chambre_agri": faker.boolean(chance_of_getting_true=45),
            "inscrit_chambre_peche": faker.boolean(chance_of_getting_true=8),
            "inscrit_union_paysans": faker.boolean(chance_of_getting_true=35),
            "inscrit_chambre_artisanat": faker.boolean(chance_of_getting_true=12),
            "inscrit_chambre_commerce": faker.boolean(chance_of_getting_true=10),
            "beneficie_dispositif_social": faker.boolean(chance_of_getting_true=30),
            "type_assurance_id": random.choice(ass_ids) if ass_ids else None,
            "num_securite_sociale": f"SS{i:010d}",
            "issu_famille_agricole": faker.boolean(chance_of_getting_true=70),
            "est_exploitant_principal": True,
            "nb_coexploitants": random.randint(0, 3),
            "nature_exploitant_id": random.choice(nat_ids) if nat_ids else None,
            "created_by_user_id": admin_user_id,
        }
        exploitant_id = conn.execute(
            pg_insert(exploitants).values(exp_row).returning(exploitants.c.id)
        ).scalar_one()

        # Insert exploitation in same commune
        lat, lng = get_point_in_commune(conn, commune_id)
        expl_row = {
            "exploitant_id": exploitant_id,
            "commune_id": commune_id,
            "nom_exploitation_fr": f"SEED-EXP-{i:03d}",
            "nom_exploitation_ar": None,
            "district_fr": faker.city()[:150],
            "district_ar": None,
            "statut_juridique_id": random.choice(statut_ids),
            "latitude": lat,
            "longitude": lng,
            "activite_exploitation_id": random.choice(activite_ids),
            "acces_reseau_electrique": faker.boolean(chance_of_getting_true=80),
            "acces_reseau_telephonique": faker.boolean(chance_of_getting_true=78),
            "type_telephone_id": random.choice(tel_ids) if tel_ids else None,
            "acces_internet": faker.boolean(chance_of_getting_true=55),
            "internet_agri": faker.boolean(chance_of_getting_true=40),
            "eac_concession": faker.boolean(chance_of_getting_true=35),
            "nb_exploitants_eac": random.randint(1, 6),
            "logement_occupant": faker.boolean(chance_of_getting_true=48),
            "nb_menages": random.randint(1, 4),
            "superficie_batie": round(random.uniform(0.2, 8.0), 2),
            "superficie_non_batie": round(random.uniform(1.0, 50.0), 2),
            "created_by_user_id": admin_user_id,
        }
        exploitation_id = conn.execute(
            pg_insert(exploitations).values(expl_row).returning(exploitations.c.id)
        ).scalar_one()

        results.append({
            "exploitant_id": exploitant_id,
            "exploitation_id": exploitation_id,
            "commune_id": commune_id,
            "agent_email": agent_email,
        })

        if i % 50 == 0:
            log(f"  {i}/{count} created...")

    log(f"  ✅ {len(results)} exploitants + exploitations created")
    return results


# ---------------------------------------------------------------------------
# STEP 5b — Blocks
# ---------------------------------------------------------------------------

def create_blocks(
    conn: Connection,
    tables: dict[str, Table],
    exploitation_ids: list[int],
) -> None:
    log(f"  Creating blocks for {len(exploitation_ids)} exploitations...")
    blocks = tables["blocks"]
    exploitations = tables["exploitations"]
    mode_n2i = fetch_named_ids(conn, tables["mode_exploitation"])
    statut_n2i = fetch_named_ids(conn, tables["statut_terre"])
    mode_ids = list(mode_n2i.values())
    statut_ids = list(statut_n2i.values())
    if not (mode_ids and statut_ids and exploitation_ids):
        return

    mode_w = [6.0 if "eai" in k else (5.0 if "eac" in k else 1.0) for k in mode_n2i]
    statut_w = [6.0 if "melk personnel" in k else 1.0 for k in statut_n2i]

    # Use combined surface (batie + non_batie) — the trigger validates against this total.
    surfaces = dict(conn.execute(
        select(
            exploitations.c.id,
            (
                func.coalesce(exploitations.c.superficie_batie, 0)
                + func.coalesce(exploitations.c.superficie_non_batie, 0)
            ).label("total"),
        )
        .where(exploitations.c.id.in_(exploitation_ids))
    ).all())

    rows = []
    for eid in exploitation_ids:
        total = float(surfaces.get(eid) or random.uniform(5.0, 50.0))
        total = max(total, 0.5)  # guard against zero/near-zero
        n_blocks = random.randint(2, max(2, min(5, int(total))))
        # Relative min/max so the partition always fits within total.
        mn = round(max(0.1, total / n_blocks * 0.15), 2)
        mx = round(min(total, total / n_blocks * 2.5), 2)
        for surf in split_surface(total, n_blocks, mn, mx):
            rows.append({
                "exploitation_id": eid,
                "mode_exploi_id": pick_weighted(mode_ids, mode_w),
                "statut_terre_id": pick_weighted(statut_ids, statut_w),
                "superficie": surf,
            })

    if rows:
        conn.execute(pg_insert(blocks).values(rows))
    log(f"  ✅ {len(rows)} blocks created")


# ---------------------------------------------------------------------------
# STEP 5c — Recensements + workflow transitions
# ---------------------------------------------------------------------------

def create_recensements_and_workflow(
    conn: Connection,
    tables: dict[str, Table],
    operational_data: list[dict],
    campaign_ids: dict[str, int],
    email_to_id: dict[str, int],
    controleur_by_wilaya: dict[str, int],
    wilaya_by_commune: dict[int, str],
) -> list[int]:
    """
    Create recensements for both campaigns with territory-consistent workflow.

    Workflow states:
      en cours → soumis (agent submits)
      soumis → validé  (controleur validates)

    Distribution: ~40% en cours, ~35% soumis, ~25% validé
    Campaign split: 60% in 2024 (national), 40% in 2026 (restricted wilayas only)
    """
    log("=== STEP 5c: Creating recensements + workflow ===")

    rec_table = tables["recensements"]
    wf_table = tables["dossier_workflow_transitions"]
    status_table = tables["recensement_status"]

    # Fetch / ensure workflow statuses exist
    existing = {
        str(r.nom_fr).strip().lower(): r.id
        for r in conn.execute(select(status_table.c.id, status_table.c.nom_fr)).all()
    }
    for sname in ("en cours", "soumis", "validé"):
        if sname not in existing:
            new_id = conn.execute(
                pg_insert(status_table).values({"nom_fr": sname, "nom_ar": sname})
                .returning(status_table.c.id)
            ).scalar_one()
            existing[sname] = new_id

    sid_enc = existing["en cours"]
    sid_soum = existing["soumis"]
    sid_val = existing.get("validé") or existing.get("valide")
    if not (sid_enc and sid_soum and sid_val):
        raise RuntimeError(f"Missing workflow statuses. Found: {list(existing.keys())}")

    camp_2024 = campaign_ids.get("2024")
    camp_2026 = campaign_ids.get("2026")

    # Separate data eligible for 2026 (restricted wilaya campaign)
    restricted = set(CAMPAGNE_2026_WILAYAS)
    data_2024 = list(operational_data)
    data_2026 = [d for d in operational_data if wilaya_by_commune.get(d["commune_id"]) in restricted]

    random.shuffle(data_2024)
    random.shuffle(data_2026)

    n_2024 = int(len(operational_data) * 0.6)
    n_2026 = min(len(data_2026), int(len(operational_data) * 0.4))

    rec_ids_all: list[int] = []
    wf_rows: list[dict] = []

    def _insert_batch(subset: list[dict], campagne_id: int, year: int) -> None:
        for entry in subset:
            agent_uid = email_to_id.get(entry["agent_email"])
            w_code = wilaya_by_commune.get(entry["commune_id"], "09")
            ctrl_uid = controleur_by_wilaya.get(w_code)

            rnd = random.random()
            if rnd < 0.40:
                status_id, phase = sid_enc, "enc"
            elif rnd < 0.75:
                status_id, phase = sid_soum, "soum"
            else:
                status_id, phase = sid_val, "val"

            rec_date = date(year, 1, 15) + timedelta(days=random.randint(0, 260))
            submit_date = rec_date + timedelta(days=random.randint(1, 7))
            ctrl_date = submit_date + timedelta(days=random.randint(3, 21))

            rec_id = conn.execute(
                pg_insert(rec_table).values({
                    "campagne_id": campagne_id,
                    "exploitation_id": entry["exploitation_id"],
                    "recenseur_id": agent_uid,
                    "controleur_id": ctrl_uid if phase in ("soum", "val") else None,
                    "date_recensement": rec_date,
                    "date_controle": ctrl_date if phase == "val" else None,
                    "status_id": status_id,
                }).returning(rec_table.c.id)
            ).scalar_one()
            rec_ids_all.append(rec_id)

            # Workflow: agent submits
            if phase in ("soum", "val"):
                wf_rows.append({
                    "recensement_id": rec_id,
                    "from_status_id": sid_enc,
                    "to_status_id": sid_soum,
                    "user_id": agent_uid,
                    "notes": "Dossier soumis pour validation",
                    "created_at": datetime.combine(submit_date, time(
                        random.randint(8, 17), random.randint(0, 59)
                    )),
                })

            # Workflow: controleur validates
            if phase == "val":
                wf_rows.append({
                    "recensement_id": rec_id,
                    "from_status_id": sid_soum,
                    "to_status_id": sid_val,
                    "user_id": ctrl_uid or agent_uid,
                    "notes": "Validé après vérification terrain",
                    "created_at": datetime.combine(ctrl_date, time(
                        random.randint(8, 17), random.randint(0, 59)
                    )),
                })

    _insert_batch(data_2024[:n_2024], camp_2024, 2024)
    _insert_batch(data_2026[:n_2026], camp_2026, 2026)

    if wf_rows:
        conn.execute(pg_insert(wf_table).values(wf_rows))

    # Summary
    total_rec = conn.execute(select(func.count(rec_table.c.id))).scalar_one()
    total_wf = conn.execute(select(func.count(wf_table.c.id))).scalar_one()
    log(f"  Recensements: {total_rec} ({n_2024} in 2024, {n_2026} in 2026)")
    log(f"  Workflow transitions: {total_wf}")
    for label, sid in [("en cours", sid_enc), ("soumis", sid_soum), ("validé", sid_val)]:
        n = conn.execute(
            select(func.count(rec_table.c.id)).where(rec_table.c.status_id == sid)
        ).scalar_one()
        log(f"    {label}: {n}")

    return rec_ids_all


# ---------------------------------------------------------------------------
# STEP 5d — Census detail data (reused from original)
# ---------------------------------------------------------------------------

def create_recensement_details(
    conn: Connection, tables: dict[str, Table], recensement_ids: list[int]
) -> None:
    log(f"=== STEP 5d: Census detail tables ({len(recensement_ids)} dossiers) ===")
    if not recensement_ids:
        return

    type_sup_ids = fetch_ids(conn, tables["type_superficie"])
    type_cult_n2i = fetch_named_ids(conn, tables["type_culture"])
    type_arbre_n2i = fetch_named_ids(conn, tables["type_arbre"])
    type_anim_n2i = fetch_named_ids(conn, tables["type_animal"])
    cat_bovin_ids = fetch_ids(conn, tables["categorie_bovin"])
    type_avic_ids = fetch_ids(conn, tables["type_aviculture"])
    type_ruche_ids = fetch_ids(conn, tables["type_ruche"])
    type_bat_ids = fetch_ids(conn, tables["type_batiment"])
    type_mat_ids = fetch_ids(conn, tables["type_materiel"])
    type_trav_ids = fetch_ids(conn, tables["type_travail"])
    sexe_ids = fetch_ids(conn, tables["sexe"])
    type_temps_ids = fetch_ids(conn, tables["type_temps_travail"])
    type_ouv_ids = fetch_ids(conn, tables["type_ouvrage_eau"])
    irrig_n2i = fetch_named_ids(conn, tables["mode_irrigation"])
    type_fin_ids = fetch_ids(conn, tables["type_financement"])
    type_cred_ids = fetch_ids(conn, tables["type_credit_bancaire"])
    type_sout_ids = fetch_ids(conn, tables["type_soutien_public"])
    type_org_ids = fetch_ids(conn, tables["type_organisation_agricole"])
    type_ecoul_ids = fetch_ids(conn, tables["type_ecoulement"])
    type_march_ids = fetch_ids(conn, tables["type_marche"])

    # Zone per recensement
    rec_t = tables["recensements"]
    expl_t = tables["exploitations"]
    comm_t = tables["communes"]
    wil_t = tables["wilayas"]
    zone_rows = conn.execute(
        select(rec_t.c.id, wil_t.c.code)
        .select_from(
            rec_t
            .join(expl_t, rec_t.c.exploitation_id == expl_t.c.id)
            .join(comm_t, expl_t.c.commune_id == comm_t.c.id)
            .join(wil_t, comm_t.c.wilaya_id == wil_t.c.id)
        )
        .where(rec_t.c.id.in_(recensement_ids))
    ).all()
    zone_by_rec = {r.id: get_zone(str(r.code) if r.code else None) for r in zone_rows}

    cult_ids = list(type_cult_n2i.values())
    arbre_ids = list(type_arbre_n2i.values())
    anim_ids = list(type_anim_n2i.values())
    irrig_ids = [v for k, v in irrig_n2i.items() if "goutte" in k or "gravitaire" in k] or list(irrig_n2i.values())

    n_cult = match_ids_by_keywords(type_cult_n2i, ["mara", "legume", "légume", "pomme", "tomate"])
    p_cult = match_ids_by_keywords(type_cult_n2i, ["ble", "blé", "orge", "fourrag"])
    s_cult = match_ids_by_keywords(type_cult_n2i, ["mara", "legume", "légume", "fourrag"])
    n_tree = match_ids_by_keywords(type_arbre_n2i, ["oliv", "agrum", "fig"])
    p_tree = match_ids_by_keywords(type_arbre_n2i, ["amand", "pistach"])
    s_tree = match_ids_by_keywords(type_arbre_n2i, ["palm", "dattier"])
    n_anim = match_ids_by_keywords(type_anim_n2i, ["bovin", "caprin"])
    p_anim = match_ids_by_keywords(type_anim_n2i, ["ovin", "bovin"])
    s_anim = match_ids_by_keywords(type_anim_n2i, ["camel", "caprin"])

    sup_rows, cult_rows, arb_rows, chep_rows = [], [], [], []
    bov_rows, avic_rows, apic_rows = [], [], []
    bat_rows, mat_rows, main_rows, men_rows = [], [], [], []
    ouv_rows, irr_rows = [], []
    fin_rows, cred_rows, sout_rows, org_rows = [], [], [], []
    ecoul_rows, march_rows = [], []

    for rec_id in recensement_ids:
        z = zone_by_rec.get(rec_id, "plateaux")
        pc, pt, pa = (
            (n_cult, n_tree, n_anim) if z == "north" else
            (s_cult, s_tree, s_anim) if z == "sahara" else
            (p_cult, p_tree, p_anim)
        )
        av_range = (1, 2) if z == "north" else ((0, 1) if z == "sahara" else (1, 1))

        for ts in random.sample(type_sup_ids, k=min(len(type_sup_ids), random.randint(2, 4))):
            sup_rows.append({"recensement_id": rec_id, "type_superficie_id": ts,
                             "surface_sec": round(random.uniform(1, 35), 2),
                             "surface_irrigue": round(random.uniform(0.2, 15), 2)})

        for idx, c in enumerate(weighted_unique_pick(cult_ids, pc, random.randint(2, 5), 6)):
            dom = idx == 0
            cult_rows.append({"recensement_id": rec_id, "type_culture_id": c,
                               "surface_sec": round(random.uniform(8, 30) if dom else random.uniform(0.5, 8), 2),
                               "surface_irrigue": round(random.uniform(1, 12) if dom else random.uniform(0.2, 4), 2),
                               "surface_intercalaire": round(random.uniform(0, 3), 2)})

        for a in weighted_unique_pick(arbre_ids, pt, random.randint(1, 3), 7):
            lo, hi = (80, 500) if a in set(pt) else (10, 220)
            arb_rows.append({"recensement_id": rec_id, "type_arbre_id": a, "nombre": random.randint(lo, hi)})

        for a in weighted_unique_pick(anim_ids, pa, random.randint(2, 4), 7):
            tot = random.randint(80, 200) if a in set(pa) else random.randint(5, 70)
            chep_rows.append({"recensement_id": rec_id, "animal_type_id": a, "nombre_total": tot,
                               "nb_femelle": max(1, int(tot * random.uniform(0.35, 0.65)))})

        for cb in random.sample(cat_bovin_ids, k=min(len(cat_bovin_ids), random.randint(1, 2))):
            bov_rows.append({"recensement_id": rec_id, "categorie_bovin_id": cb, "nombre": random.randint(3, 35)})

        for av in random.sample(type_avic_ids, k=min(len(type_avic_ids), random.randint(*av_range))):
            avic_rows.append({"recensement_id": rec_id, "type_aviculture_id": av,
                               "nb_ponte": random.randint(0, 120), "nb_chaire": random.randint(0, 180)})

        for ru in random.sample(type_ruche_ids, k=min(len(type_ruche_ids), 1)):
            tot = random.randint(5, 120)
            apic_rows.append({"recensement_id": rec_id, "type_ruche_id": ru,
                               "nb_ruches_total": tot, "nb_ruches_pleine": random.randint(1, tot)})

        for b in random.sample(type_bat_ids, k=min(len(type_bat_ids), random.randint(1, 3))):
            bat_rows.append({"recensement_id": rec_id, "type_batiment_id": b,
                              "nombre": random.randint(1, 5), "surface": round(random.uniform(8, 300), 2)})

        for m in random.sample(type_mat_ids, k=min(len(type_mat_ids), random.randint(1, 4))):
            mat_rows.append({"recensement_id": rec_id, "type_materiel_id": m, "nombre": random.randint(1, 4)})

        if type_trav_ids and sexe_ids and type_temps_ids:
            main_rows.append({"recensement_id": rec_id,
                               "type_travail_id": random.choice(type_trav_ids),
                               "sexe_id": random.choice(sexe_ids),
                               "type_temps_id": random.choice(type_temps_ids),
                               "nb": random.randint(1, 20)})

        men_rows.append({"recensement_id": rec_id,
                          "nb_personnes": random.randint(2, 12),
                          "nb_adultes": random.randint(1, 8),
                          "nb_enfants": random.randint(0, 6)})

        for o in random.sample(type_ouv_ids, k=min(len(type_ouv_ids), random.randint(1, 2))):
            ouv_rows.append({"recensement_id": rec_id, "type_ouvrage_id": o, "nombre": random.randint(1, 3)})

        for ir in random.sample(irrig_ids, k=min(len(irrig_ids), random.randint(1, 2))):
            irr_rows.append({"recensement_id": rec_id, "mode_irrigation_id": ir,
                              "surface": round(random.uniform(1, 25), 2)})

        for tf in random.sample(type_fin_ids, k=min(len(type_fin_ids), random.randint(1, 2))):
            fin_rows.append({"recensement_id": rec_id, "type_financement_id": tf})

        for tc in random.sample(type_cred_ids, k=min(len(type_cred_ids), random.randint(0, 2))):
            cred_rows.append({"recensement_id": rec_id, "type_credit_id": tc})

        for ts in random.sample(type_sout_ids, k=min(len(type_sout_ids), random.randint(0, 2))):
            sout_rows.append({"recensement_id": rec_id, "type_soutien_id": ts})

        for to in random.sample(type_org_ids, k=min(len(type_org_ids), random.randint(0, 2))):
            org_rows.append({"recensement_id": rec_id, "type_organisation_id": to})

        for te in random.sample(type_ecoul_ids, k=min(len(type_ecoul_ids), random.randint(1, 2))):
            ecoul_rows.append({"recensement_id": rec_id, "type_ecoulement_id": te})

        for tm in random.sample(type_march_ids, k=min(len(type_march_ids), random.randint(1, 2))):
            march_rows.append({"recensement_id": rec_id, "type_marche_id": tm})

    upsert_pk(conn, tables["superficies"],          sup_rows,   ["recensement_id", "type_superficie_id"])
    upsert_pk(conn, tables["cultures"],             cult_rows,  ["recensement_id", "type_culture_id"])
    upsert_pk(conn, tables["arbres"],               arb_rows,   ["recensement_id", "type_arbre_id"])
    upsert_pk(conn, tables["cheptel"],              chep_rows,  ["recensement_id", "animal_type_id"])
    upsert_pk(conn, tables["bovins"],               bov_rows,   ["recensement_id", "categorie_bovin_id"])
    upsert_pk(conn, tables["aviculture"],           avic_rows,  ["recensement_id", "type_aviculture_id"])
    upsert_pk(conn, tables["apiculture"],           apic_rows,  ["recensement_id", "type_ruche_id"])
    upsert_pk(conn, tables["batiments"],            bat_rows,   ["recensement_id", "type_batiment_id"])
    upsert_pk(conn, tables["materiels"],            mat_rows,   ["recensement_id", "type_materiel_id"])
    upsert_pk(conn, tables["main_oeuvre"],          main_rows,  ["recensement_id", "type_travail_id", "sexe_id", "type_temps_id"])
    upsert_pk(conn, tables["menage_agricole"],      men_rows,   ["recensement_id"])
    upsert_pk(conn, tables["ouvrages_eau"],         ouv_rows,   ["recensement_id", "type_ouvrage_id"])
    upsert_pk(conn, tables["irrigation"],           irr_rows,   ["recensement_id", "mode_irrigation_id"])
    upsert_pk(conn, tables["financements"],         fin_rows,   ["recensement_id", "type_financement_id"])
    upsert_pk(conn, tables["credit_bancaire"],      cred_rows,  ["recensement_id", "type_credit_id"])
    upsert_pk(conn, tables["soutien_public"],       sout_rows,  ["recensement_id", "type_soutien_id"])
    upsert_pk(conn, tables["organisations_agricoles"], org_rows, ["recensement_id", "type_organisation_id"])
    upsert_pk(conn, tables["ecoulements_produits"], ecoul_rows, ["recensement_id", "type_ecoulement_id"])
    upsert_pk(conn, tables["marches_produits"],     march_rows, ["recensement_id", "type_marche_id"])

    log(f"  ✅ Census detail tables populated")


# ---------------------------------------------------------------------------
# STEP 6 — Integrity validation
# ---------------------------------------------------------------------------

def validate_integrity(conn: Connection, tables: dict[str, Table]) -> None:
    """
    Verify seeded data respects RBAC, territory, campaign scope, and workflow rules.
    """
    log("=== STEP 6: Integrity validation ===")
    errors: list[str] = []

    # 1. All agents must have ≥1 territory
    agent_role_id = conn.execute(
        select(tables["roles"].c.id).where(tables["roles"].c.name == "agent")
    ).scalar_one_or_none()
    if agent_role_id:
        no_terr = conn.execute(text("""
            SELECT u.email FROM users u
            JOIN user_roles ur ON ur.user_id = u.id
            WHERE ur.role_id = :rid
            AND NOT EXISTS (
                SELECT 1 FROM user_territories ut WHERE ut.user_id = u.id
            )
        """), {"rid": agent_role_id}).all()
        if no_terr:
            errors.append(f"Agents without territory: {[r.email for r in no_terr]}")

    # 2. Recensements are created by agents within their territory
    out_of_territory = conn.execute(text("""
        SELECT COUNT(*) FROM recensements r
        JOIN exploitations e ON e.id = r.exploitation_id
        JOIN communes c ON c.id = e.commune_id
        JOIN wilayas w ON w.id = c.wilaya_id
        WHERE r.recenseur_id IS NOT NULL
        AND NOT EXISTS (
            SELECT 1 FROM user_territories ut
            WHERE ut.user_id = r.recenseur_id
            AND (
                (ut.scope_type = 'wilaya'  AND ut.wilaya_id = w.id) OR
                (ut.scope_type = 'commune' AND ut.commune_id = c.id)
            )
        )
    """)).scalar_one()
    if out_of_territory:
        errors.append(f"Recensements outside agent territory: {out_of_territory}")

    # 3. Campaign 2026 scope (restricted to 4 wilayas)
    camp_2026 = conn.execute(
        select(tables["recensement_campagne"].c.id)
        .where(tables["recensement_campagne"].c.annee == 2026)
    ).scalar_one_or_none()
    if camp_2026:
        out_of_scope = conn.execute(text("""
            SELECT COUNT(*) FROM recensements r
            JOIN exploitations e ON e.id = r.exploitation_id
            JOIN communes c ON c.id = e.commune_id
            JOIN wilayas w ON w.id = c.wilaya_id
            WHERE r.campagne_id = :cid
            AND NOT EXISTS (
                SELECT 1 FROM campagne_territories ct
                WHERE ct.campagne_id = :cid AND ct.wilaya_id = w.id
            )
        """), {"cid": camp_2026}).scalar_one()
        if out_of_scope:
            errors.append(f"Recensements in 2026 campaign outside restricted wilayas: {out_of_scope}")

    # 4. Workflow transitions reference valid users
    bad_wf_users = conn.execute(text("""
        SELECT COUNT(*) FROM dossier_workflow_transitions t
        WHERE NOT EXISTS (SELECT 1 FROM users u WHERE u.id = t.user_id)
    """)).scalar_one()
    if bad_wf_users:
        errors.append(f"Workflow transitions with invalid user_id: {bad_wf_users}")

    # 5. All exploitations are in a valid commune
    bad_commune = conn.execute(text("""
        SELECT COUNT(*) FROM exploitations e
        WHERE NOT EXISTS (SELECT 1 FROM communes c WHERE c.id = e.commune_id)
    """)).scalar_one()
    if bad_commune:
        errors.append(f"Exploitations referencing non-existent communes: {bad_commune}")

    if errors:
        log("  ⚠  INTEGRITY ISSUES:")
        for e in errors:
            log(f"     ❌ {e}")
    else:
        log("  ✅ All integrity checks passed")


# ---------------------------------------------------------------------------
# CLI + main
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Idempotent seed for agricultural census platform (RBAC + Territory + Campaign + Workflow)"
    )
    parser.add_argument("--db-url", default=os.getenv("DATABASE_URL", DEFAULT_DB_URL),
                        help="PostgreSQL connection URL")
    parser.add_argument("--exploitants", type=int, default=200,
                        help="Number of exploitants/exploitations to generate (default: 200)")
    parser.add_argument("--clean-only", action="store_true",
                        help="Only clean operational data — do not seed new data")
    parser.add_argument("--faker-locale", default="fr_FR")
    parser.add_argument("--seed", type=int, default=42,
                        help="Random seed for reproducibility (default: 42)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    random.seed(args.seed)
    faker = Faker(args.faker_locale)
    Faker.seed(args.seed)

    print(f"\n{'='*62}")
    print(f"  SEED DATA — RBAC + Territory + Campaign + Workflow")
    print(f"{'='*62}")
    print(f"  DB         : {args.db_url}")
    print(f"  Exploitants: {args.exploitants}")
    print(f"  Rand seed  : {args.seed}")
    print(f"  Mode       : {'clean-only' if args.clean_only else 'full seed'}")
    print()

    engine = create_engine(
        args.db_url,
        future=True,
        connect_args={"client_encoding": "utf8"},
    )

    with engine.begin() as conn:
        tables = reflect_tables(conn)

        # STEP 1 — Validate geography
        validate_geography(conn, tables)

        # STEP 2 — Clean operational data (always done first)
        clean_operational_data(conn, tables)

        if args.clean_only:
            print("\n  Clean-only mode complete.\n")
            return

        # STEP 3 — Users + territories + permissions
        email_to_id, agent_commune_map, controleur_by_wilaya = (
            create_users_and_territories(conn, tables, faker)
        )
        admin_uid = email_to_id[f"admin@{SEED_EMAIL_DOMAIN}"]

        # Build wilaya_id_by_code map
        wil_rows = conn.execute(
            select(tables["wilayas"].c.id, tables["wilayas"].c.code)
            .where(tables["wilayas"].c.code.in_(SEED_WILAYA_CODES))
        ).all()
        wilaya_id_by_code: dict[str, int] = {str(r.code).zfill(2): r.id for r in wil_rows}

        # STEP 4 — Campaigns
        campaign_ids = create_campaigns(conn, tables, admin_uid, wilaya_id_by_code)

        # Build commune → wilaya_code map (all communes)
        comm_wil = conn.execute(
            select(tables["communes"].c.id, tables["wilayas"].c.code)
            .join(tables["wilayas"], tables["communes"].c.wilaya_id == tables["wilayas"].c.id)
        ).all()
        wilaya_by_commune: dict[int, str] = {r.id: str(r.code).zfill(2) for r in comm_wil}

        # STEP 5a — Exploitants + Exploitations
        operational_data = create_exploitants_and_exploitations(
            conn, tables, faker, agent_commune_map, admin_uid, count=args.exploitants
        )

        # STEP 5b — Blocks
        create_blocks(conn, tables, [d["exploitation_id"] for d in operational_data])

        # STEP 5c — Recensements + Workflow
        rec_ids = create_recensements_and_workflow(
            conn, tables, operational_data, campaign_ids,
            email_to_id, controleur_by_wilaya, wilaya_by_commune,
        )

        # STEP 5d — Census detail data
        create_recensement_details(conn, tables, rec_ids)

        # STEP 6 — Integrity validation
        validate_integrity(conn, tables)

    print(f"\n{'='*62}")
    print(f"  ✅ Seeding completed successfully.")
    print()
    print(f"  Credentials (password for all: {DEFAULT_PASSWORD})")
    print(f"  {'─'*58}")
    print(f"  {'Email':<40} {'Role':<14} Scope")
    print(f"  {'─'*58}")
    users_summary = [
        (f"admin@{SEED_EMAIL_DOMAIN}",                      "admin",       "national"),
        (f"supervisor.nord@{SEED_EMAIL_DOMAIN}",            "supervisor",  "Blida/Alger/Tipaza"),
        (f"supervisor.est@{SEED_EMAIL_DOMAIN}",             "supervisor",  "Sétif/Constantine"),
        (f"controleur.blida@{SEED_EMAIL_DOMAIN}",           "controleur",  "Blida (09)"),
        (f"controleur.tipaza@{SEED_EMAIL_DOMAIN}",          "controleur",  "Tipaza (42)"),
        (f"controleur.setif@{SEED_EMAIL_DOMAIN}",           "controleur",  "Sétif (19)"),
        (f"controleur.constantine@{SEED_EMAIL_DOMAIN}",     "controleur",  "Constantine (25)"),
        (f"agent01..10@{SEED_EMAIL_DOMAIN}",                "agent",       "communes (wilaya-specific)"),
    ]
    for email, role, scope in users_summary:
        print(f"  {email:<40} {role:<14} {scope}")
    print(f"  {'─'*58}")
    print(f"  Campaigns: 2024 (national/clôturée) | 2026 (active/zone)")
    print(f"{'='*62}\n")


if __name__ == "__main__":
    main()
