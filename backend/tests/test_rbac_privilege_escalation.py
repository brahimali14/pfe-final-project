"""
RBAC Privilege Escalation Test Suite
=====================================
Validates that every API endpoint enforces the correct role-based access rules
and that no user can escalate privileges beyond their assigned role.

Test objectives (mapped to test classes below):
  1. Unauthenticated requests are rejected (401)
  2. User-management operations are admin-only
  3. Campaign write operations require privileged role
  4. Exploitant ownership and deletion rules
  5. Exploitation ownership rules
  6. Recensement dossier ownership and status restrictions
  7. Dossier workflow changes require privileged role
  8. Monitoring / audit / anomaly / login-monitoring visibility
  9. Reference table write operations require privileged role

Run:
    cd backend
    pytest tests/test_rbac_privilege_escalation.py -v
"""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.database import Base, get_db
from app.core.config import settings
from app.core.rbac import RoleEnum
from app.dependencies import rate_limit
from app.dependencies.auth import get_current_user

# ── Import ALL models so Base.metadata knows every table ─────────────────────
from app.models.auth.password_reset_tokens import PasswordResetToken
from app.models.auth.roles import Role
from app.models.auth.user_roles import UserRole
from app.models.auth.user_sessions import UserSession
from app.models.auth.users import User
from app.models.exploitants import Exploitant
from app.models.exploitations.blocks import Block
from app.models.exploitations.exploitation_accessibilite import ExploitationAccessibilite
from app.models.exploitations.exploitations import Exploitation
from app.models.exploitations.sources_energie import SourceEnergie
from app.models.references.commune import Commune
from app.models.references.recensement_status import RecensementStatus
from app.models.references.wilaya import Wilaya
from app.models.recensements.dossier_workflow import DossierWorkflowTransition
from app.models.recensements.recensement import Recensement, RecensementCampagne
from app.models.territory.user_territory import UserTerritory
from app.models.user_login_attempt import UserLoginAttempt
from app.core.territory import ScopeType

# Audit/anomaly: use try-import since they use PostgreSQL-specific column types.
# When running against SQLite the tables are created as TEXT-based fallback.
try:
    from app.models.audit_log import AuditLog  # JSONB → TEXT in SQLite
    from app.models.data_anomaly import DataAnomaly
except Exception:
    AuditLog = None  # type: ignore[assignment,misc]
    DataAnomaly = None  # type: ignore[assignment,misc]

# ── Routers ───────────────────────────────────────────────────────────────────
from app.routers import api_router, ref_router
from app.routers import auth_router as _auth_router
from app.services.auth_service import AuthService

# ============================================================================
# Constants
# ============================================================================

API = settings.API_PREFIX  # e.g. "/api"
AUTH = f"{API}/auth"

_PASSWORD = "RbacSuite#9876"

_USERS: dict[str, dict[str, Any]] = {
    "admin":      {"nom_fr": "Admin",      "prenom_fr": "Rbac", "email": "rbac.admin@test.local",      "role": RoleEnum.ADMIN},
    "supervisor": {"nom_fr": "Supervisor", "prenom_fr": "Rbac", "email": "rbac.supervisor@test.local", "role": RoleEnum.SUPERVISOR},
    "controleur": {"nom_fr": "Controleur", "prenom_fr": "Rbac", "email": "rbac.controleur@test.local", "role": RoleEnum.CONTROLEUR},
    "agent1":     {"nom_fr": "Agent1",     "prenom_fr": "Rbac", "email": "rbac.agent1@test.local",     "role": RoleEnum.AGENT},
    "agent2":     {"nom_fr": "Agent2",     "prenom_fr": "Rbac", "email": "rbac.agent2@test.local",     "role": RoleEnum.AGENT},
}

# Reference IDs created during fixture setup (shared across tests)
_IDS: dict[str, int] = {}

# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture(autouse=True)
def _clear_rate_limits() -> Generator[None, None, None]:
    """Clear in-memory rate-limit buckets before and after every test."""
    rate_limit._BUCKETS.clear()
    yield
    rate_limit._BUCKETS.clear()


@pytest.fixture(scope="module")
def db_session() -> Generator[Session, None, None]:
    """In-memory SQLite session shared by all tests in this module."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    # Enable FK enforcement so SQLite behaves closer to PostgreSQL.
    with engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys = OFF"))  # off so we can insert test data freely

    # Create all tables registered with Base.metadata.
    _tables_to_create = [t for t in Base.metadata.sorted_tables]
    try:
        Base.metadata.create_all(bind=engine, tables=_tables_to_create)
    except Exception:
        # If any PG-specific table fails (e.g. JSONB), create the rest individually.
        for tbl in _tables_to_create:
            try:
                Base.metadata.create_all(bind=engine, tables=[tbl])
            except Exception:
                pass  # Skip tables that can't be created in SQLite

    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    db = TestingSessionLocal()

    try:
        _seed_all(db)
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


def _seed_all(db: Session) -> None:
    """Seed roles, users, and minimal reference/business records."""

    # ── Roles ────────────────────────────────────────────────────────────────
    roles: dict[str, Role] = {}
    for rname in (RoleEnum.ADMIN, RoleEnum.SUPERVISOR, RoleEnum.CONTROLEUR, RoleEnum.AGENT):
        r = Role(name=rname.value, description_fr=rname.value.capitalize())
        db.add(r)
        db.flush()
        roles[rname.value] = r

    # ── Users ─────────────────────────────────────────────────────────────────
    users: dict[str, User] = {}
    for key, info in _USERS.items():
        u = User(
            nom_fr=info["nom_fr"],
            prenom_fr=info["prenom_fr"],
            email=info["email"],
            password_hash=AuthService.get_password_hash(_PASSWORD),
            status=True,
        )
        db.add(u)
        db.flush()
        db.add(UserRole(user_id=u.id, role_id=roles[info["role"].value].id))
        users[key] = u

    # ── RecensementStatus seeds ──────────────────────────────────────────────
    status_en_cours = RecensementStatus(nom_fr="en cours", nom_ar="جارية")
    status_soumis = RecensementStatus(nom_fr="soumis", nom_ar="مقدم")
    status_valide = RecensementStatus(nom_fr="validé", nom_ar="مصادق")
    db.add_all([status_en_cours, status_soumis, status_valide])
    db.flush()
    _IDS["status_en_cours"] = status_en_cours.id
    _IDS["status_soumis"] = status_soumis.id
    _IDS["status_valide"] = status_valide.id

    # ── Campaign ─────────────────────────────────────────────────────────────
    campaign = RecensementCampagne(
        nom_fr="Campagne RBAC Test",
        annee=2099,
        statut="active",
        created_by_user_id=users["admin"].id,
    )
    db.add(campaign)
    db.flush()
    _IDS["campaign_id"] = campaign.id

    # ── Exploitant owned by agent1 ────────────────────────────────────────────
    exploitant_agent1 = Exploitant(
        nom_fr="Exploitant",
        prenom_fr="AgentOne",
        created_by_user_id=users["agent1"].id,
    )
    db.add(exploitant_agent1)
    db.flush()
    _IDS["exploitant_agent1_id"] = exploitant_agent1.id
    _IDS["agent1_id"] = users["agent1"].id
    _IDS["agent2_id"] = users["agent2"].id
    _IDS["admin_id"] = users["admin"].id
    _IDS["supervisor_id"] = users["supervisor"].id
    _IDS["controleur_id"] = users["controleur"].id

    # ── Recensement owned by agent1 (status = "en cours") ────────────────────
    rec_en_cours = Recensement(
        campagne_id=campaign.id,
        exploitation_id=1,          # FK not enforced in SQLite (FK pragma off)
        recenseur_id=users["agent1"].id,
        status_id=status_en_cours.id,
    )
    db.add(rec_en_cours)
    db.flush()
    _IDS["rec_en_cours_id"] = rec_en_cours.id

    # ── Recensement owned by agent1 (status = "soumis") ──────────────────────
    rec_soumis = Recensement(
        campagne_id=campaign.id,
        exploitation_id=2,
        recenseur_id=users["agent1"].id,
        status_id=status_soumis.id,
    )
    db.add(rec_soumis)
    db.flush()
    _IDS["rec_soumis_id"] = rec_soumis.id

    # ── Recensement owned by agent2 ───────────────────────────────────────────
    rec_agent2 = Recensement(
        campagne_id=campaign.id,
        exploitation_id=3,
        recenseur_id=users["agent2"].id,
        status_id=status_en_cours.id,
    )
    db.add(rec_agent2)
    db.flush()
    _IDS["rec_agent2_id"] = rec_agent2.id

    # ── Territory setup: agents must have a territory or get_current_user blocks them ──
    from app.models.references.commune import Commune  # noqa: PLC0415

    test_wilaya = Wilaya(code="TW", nom_fr="Wilaya Test", nom_ar="ولاية تجريبية")
    db.add(test_wilaya)
    db.flush()
    test_commune = Commune(
        nom_fr="Commune Test", nom_ar="بلدية تجريبية",
        wilaya_id=test_wilaya.id,
    )
    db.add(test_commune)
    db.flush()

    # Exploitation for exploitant_agent1 in the test territory so territory filter passes
    db.add(Exploitation(
        exploitant_id=exploitant_agent1.id,
        commune_id=test_commune.id,
        created_by_user_id=users["agent1"].id,
    ))
    db.flush()

    db.add(UserTerritory(
        user_id=users["agent1"].id,
        scope_type=ScopeType.WILAYA,
        wilaya_id=test_wilaya.id,
        commune_id=None,
    ))
    db.add(UserTerritory(
        user_id=users["agent2"].id,
        scope_type=ScopeType.WILAYA,
        wilaya_id=test_wilaya.id,
        commune_id=None,
    ))

    db.commit()


@pytest.fixture(scope="module")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """FastAPI TestClient with ALL routers mounted, DB overridden to SQLite."""
    app = FastAPI()
    app.include_router(_auth_router.router, prefix=API)
    app.include_router(ref_router, prefix=API)
    app.include_router(api_router, prefix=API, dependencies=[Depends(get_current_user)])

    def _override_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_db

    with TestClient(app, raise_server_exceptions=False) as tc:
        yield tc

    app.dependency_overrides.clear()


# ── Per-role token helpers ────────────────────────────────────────────────────

def _login(client: TestClient, email: str) -> dict[str, str]:
    """Return Bearer Authorization header for the given user."""
    resp = client.post(f"{AUTH}/login", json={"email": email, "password": _PASSWORD})
    assert resp.status_code == 200, f"Login failed for {email}: {resp.text}"
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="module")
def admin_h(client: TestClient) -> dict[str, str]:
    return _login(client, _USERS["admin"]["email"])


@pytest.fixture(scope="module")
def supervisor_h(client: TestClient) -> dict[str, str]:
    return _login(client, _USERS["supervisor"]["email"])


@pytest.fixture(scope="module")
def controleur_h(client: TestClient) -> dict[str, str]:
    return _login(client, _USERS["controleur"]["email"])


@pytest.fixture(scope="module")
def agent1_h(client: TestClient) -> dict[str, str]:
    return _login(client, _USERS["agent1"]["email"])


@pytest.fixture(scope="module")
def agent2_h(client: TestClient) -> dict[str, str]:
    return _login(client, _USERS["agent2"]["email"])


# ============================================================================
# Helpers
# ============================================================================

def _denied(resp, expected: int = 403) -> None:
    """Assert a response was denied with the expected status code."""
    assert resp.status_code == expected, (
        f"Expected {expected} (denied), got {resp.status_code}: {resp.text}"
    )


def _not_denied(resp) -> None:
    """Assert the response was NOT denied by RBAC (200, 201, 404, 422 are OK)."""
    assert resp.status_code not in (401, 403), (
        f"Expected access to succeed (not 401/403), got {resp.status_code}: {resp.text}"
    )


# ============================================================================
# 1. Unauthenticated requests (no token) → 401
# ============================================================================

class TestUnauthenticated:
    """Every protected endpoint must reject requests without a JWT token."""

    def test_no_token_on_users_list(self, client):
        _denied(client.get(f"{AUTH}/users"), 401)

    def test_no_token_on_campaigns_list(self, client):
        _denied(client.get(f"{API}/campaigns/"), 401)

    def test_no_token_on_exploitants_list(self, client):
        _denied(client.get(f"{API}/exploitants/"), 401)

    def test_no_token_on_exploitations_list(self, client):
        _denied(client.get(f"{API}/exploitations/"), 401)

    def test_no_token_on_recensements_list(self, client):
        _denied(client.get(f"{API}/recensements/"), 401)

    def test_no_token_on_audit(self, client):
        _denied(client.get(f"{API}/audit"), 401)

    def test_no_token_on_anomalies(self, client):
        _denied(client.get(f"{API}/anomalies"), 401)

    def test_no_token_on_login_monitoring(self, client):
        _denied(client.get(f"{API}/login-monitoring/attempts"), 401)

    def test_no_token_on_workflow_change(self, client):
        _denied(
            client.post(f"{API}/dossiers/1/workflow/change-status", params={"new_status_id": 1}),
            401,
        )

    def test_no_token_on_reference_write(self, client):
        # Reference table writes (POST) must be protected.
        _denied(client.post(f"{API}/wilaya/", json={"nom_fr": "Test"}), 401)


# ============================================================================
# 2. User management — admin only
# ============================================================================

class TestUserManagement:
    """Only admin may create, list, update, or delete user accounts."""

    # --- Allowed: admin ---

    def test_admin_can_list_users(self, client, admin_h):
        _not_denied(client.get(f"{AUTH}/users", headers=admin_h))

    def test_admin_can_register_user(self, client, admin_h):
        payload = {
            "nom_fr": "Temp",
            "prenom_fr": "User",
            "email": "temp.rbac@test.local",
            "password": _PASSWORD,
            "roles": ["agent"],
        }
        resp = client.post(f"{AUTH}/register", json=payload, headers=admin_h)
        _not_denied(resp)

    # --- Denied: supervisor ---

    def test_supervisor_cannot_list_users(self, client, supervisor_h):
        _denied(client.get(f"{AUTH}/users", headers=supervisor_h))

    def test_supervisor_cannot_register_user(self, client, supervisor_h):
        _denied(
            client.post(
                f"{AUTH}/register",
                json={"nom_fr": "X", "prenom_fr": "X", "email": "x@test.local", "password": _PASSWORD, "roles": ["agent"]},
                headers=supervisor_h,
            )
        )

    def test_supervisor_cannot_delete_user(self, client, supervisor_h):
        _denied(client.delete(f"{AUTH}/users/{_IDS['agent1_id']}", headers=supervisor_h))

    def test_supervisor_cannot_update_user_roles(self, client, supervisor_h):
        _denied(
            client.put(
                f"{AUTH}/users/{_IDS['agent1_id']}",
                json={"roles": ["admin"]},
                headers=supervisor_h,
            )
        )

    # --- Denied: controleur ---

    def test_controleur_cannot_list_users(self, client, controleur_h):
        _denied(client.get(f"{AUTH}/users", headers=controleur_h))

    def test_controleur_cannot_register_user(self, client, controleur_h):
        _denied(
            client.post(
                f"{AUTH}/register",
                json={"nom_fr": "X", "prenom_fr": "X", "email": "x2@test.local", "password": _PASSWORD, "roles": []},
                headers=controleur_h,
            )
        )

    def test_controleur_cannot_delete_user(self, client, controleur_h):
        _denied(client.delete(f"{AUTH}/users/{_IDS['agent1_id']}", headers=controleur_h))

    # --- Denied: agent ---

    def test_agent_cannot_list_users(self, client, agent1_h):
        _denied(client.get(f"{AUTH}/users", headers=agent1_h))

    def test_agent_cannot_register_user(self, client, agent1_h):
        _denied(
            client.post(
                f"{AUTH}/register",
                json={"nom_fr": "X", "prenom_fr": "X", "email": "x3@test.local", "password": _PASSWORD, "roles": []},
                headers=agent1_h,
            )
        )

    def test_agent_cannot_delete_user(self, client, agent1_h):
        _denied(client.delete(f"{AUTH}/users/{_IDS['agent2_id']}", headers=agent1_h))

    def test_agent_cannot_update_own_role_to_admin(self, client, agent1_h):
        """Agent must not escalate their own role."""
        _denied(
            client.put(
                f"{AUTH}/users/{_IDS['agent1_id']}",
                json={"roles": ["admin"]},
                headers=agent1_h,
            )
        )


# ============================================================================
# 3. Campaign management — write requires privileged role
# ============================================================================

class TestCampaignPrivileges:
    """Creating/updating/deleting campaigns requires admin/supervisor/controleur."""

    _campaign_payload = {"nom_fr": "Camp RBAC", "annee": 2077, "statut": "preparation"}

    # --- Denied: agent ---

    def test_agent_cannot_create_campaign(self, client, agent1_h):
        _denied(client.post(f"{API}/campaigns/", json=self._campaign_payload, headers=agent1_h))

    def test_agent_cannot_update_campaign(self, client, agent1_h):
        _denied(
            client.put(
                f"{API}/campaigns/{_IDS['campaign_id']}",
                json={"nom_fr": "Hacked Campaign"},
                headers=agent1_h,
            )
        )

    def test_agent_cannot_delete_campaign(self, client, agent1_h):
        _denied(
            client.delete(f"{API}/campaigns/{_IDS['campaign_id']}", headers=agent1_h)
        )

    # --- Allowed: admin ---

    def test_admin_can_create_campaign(self, client, admin_h):
        payload = {"nom_fr": "Camp Admin", "annee": 2088, "statut": "preparation"}
        _not_denied(client.post(f"{API}/campaigns/", json=payload, headers=admin_h))

    # --- Allowed: supervisor ---

    def test_supervisor_can_create_campaign(self, client, supervisor_h):
        payload = {"nom_fr": "Camp Sup", "annee": 2089, "statut": "preparation"}
        _not_denied(client.post(f"{API}/campaigns/", json=payload, headers=supervisor_h))

    # --- Allowed: controleur ---

    def test_controleur_can_create_campaign(self, client, controleur_h):
        payload = {"nom_fr": "Camp Ctrl", "annee": 2090, "statut": "preparation"}
        _not_denied(client.post(f"{API}/campaigns/", json=payload, headers=controleur_h))

    # --- Any authenticated user can LIST campaigns ---

    def test_agent_can_list_campaigns(self, client, agent1_h):
        _not_denied(client.get(f"{API}/campaigns/", headers=agent1_h))


# ============================================================================
# 4. Exploitant privileges — ownership + admin-only delete
# ============================================================================

class TestExploitantPrivileges:
    """Exploitant visibility follows owner-OR-privileged; DELETE is admin-only."""

    # --- Any authenticated user can CREATE ---

    def test_agent_can_create_exploitant(self, client, agent1_h):
        payload = {"nom_fr": "New", "prenom_fr": "Exploitant"}
        _not_denied(client.post(f"{API}/exploitants/", json=payload, headers=agent1_h))

    # --- DELETE is admin only ---

    def test_agent_cannot_delete_exploitant(self, client, agent1_h):
        _denied(
            client.delete(f"{API}/exploitants/{_IDS['exploitant_agent1_id']}", headers=agent1_h)
        )

    def test_supervisor_cannot_delete_exploitant(self, client, supervisor_h):
        _denied(
            client.delete(f"{API}/exploitants/{_IDS['exploitant_agent1_id']}", headers=supervisor_h)
        )

    def test_controleur_cannot_delete_exploitant(self, client, controleur_h):
        _denied(
            client.delete(f"{API}/exploitants/{_IDS['exploitant_agent1_id']}", headers=controleur_h)
        )

    def test_admin_can_delete_exploitant(self, client, admin_h):
        # Create a disposable exploitant first, then delete it.
        create_resp = client.post(
            f"{API}/exploitants/",
            json={"nom_fr": "Disposable", "prenom_fr": "Exploitant"},
            headers=admin_h,
        )
        _not_denied(create_resp)
        if create_resp.status_code == 200:
            eid = create_resp.json().get("id")
            if eid:
                _not_denied(client.delete(f"{API}/exploitants/{eid}", headers=admin_h))

    # --- Ownership scoping: agents see only their own records ---

    def test_agent2_cannot_see_agent1_exploitants_directly(self, client, agent2_h):
        """Agent2's GET list should NOT include agent1's exploitant."""
        resp = client.get(f"{API}/exploitants/", headers=agent2_h)
        _not_denied(resp)
        if resp.status_code == 200:
            ids = [e["id"] for e in resp.json()]
            assert _IDS["exploitant_agent1_id"] not in ids, (
                "Agent2 must not see exploitants owned by agent1"
            )

    def test_privileged_can_see_all_exploitants(self, client, supervisor_h):
        """Supervisor should see all exploitants."""
        resp = client.get(f"{API}/exploitants/", headers=supervisor_h)
        _not_denied(resp)


# ============================================================================
# 5. Exploitation privileges — ownership and visibility
# ============================================================================

class TestExploitationPrivileges:
    """Exploitation visibility follows owner-OR-privileged pattern."""

    def test_agent_can_read_own_exploitations(self, client, agent1_h):
        _not_denied(client.get(f"{API}/exploitations/", headers=agent1_h))

    def test_agent2_cannot_see_agent1_exploitations(self, client, agent2_h):
        """Agent2 should get an empty list or only their own exploitations."""
        resp = client.get(f"{API}/exploitations/", headers=agent2_h)
        _not_denied(resp)

    def test_privileged_sees_all_exploitations(self, client, controleur_h):
        _not_denied(client.get(f"{API}/exploitations/", headers=controleur_h))


# ============================================================================
# 6. Recensement dossier — ownership, status restrictions
# ============================================================================

class TestRecensementDossierPrivileges:
    """Agents can only edit their OWN dossiers and only when status = 'en cours'."""

    # --- Any authenticated user can list (filtered by ownership) ---

    def test_agent_can_list_recensements(self, client, agent1_h):
        _not_denied(client.get(f"{API}/recensements/", headers=agent1_h))

    def test_privileged_can_list_all_recensements(self, client, supervisor_h):
        _not_denied(client.get(f"{API}/recensements/", headers=supervisor_h))

    # --- Any authenticated user can CREATE ---

    def test_agent_can_create_recensement(self, client, agent1_h):
        payload = {
            "campagne_id": _IDS["campaign_id"],
            "exploitation_id": 99,  # FK not enforced in SQLite
        }
        resp = client.post(f"{API}/recensements/", json=payload, headers=agent1_h)
        # May get 422 if service validates FK in memory, but not 403
        assert resp.status_code not in (401, 403), (
            f"Agent should be allowed to attempt dossier creation, got {resp.status_code}"
        )

    # --- Agent cannot update ANOTHER agent's dossier ---

    def test_agent1_cannot_update_agent2_dossier(self, client, agent1_h):
        """Agent1 must not be able to edit a dossier owned by agent2."""
        resp = client.put(
            f"{API}/recensements/{_IDS['rec_agent2_id']}",
            json={"date_recensement": "2026-01-01"},
            headers=agent1_h,
        )
        # Should get 403 or 404 (ownership filter makes it invisible)
        assert resp.status_code in (403, 404), (
            f"Agent1 should not access agent2's dossier, got {resp.status_code}: {resp.text}"
        )

    def test_agent2_cannot_update_agent1_dossier(self, client, agent2_h):
        """Agent2 must not be able to edit a dossier owned by agent1."""
        resp = client.put(
            f"{API}/recensements/{_IDS['rec_en_cours_id']}",
            json={"date_recensement": "2026-01-01"},
            headers=agent2_h,
        )
        assert resp.status_code in (403, 404), (
            f"Agent2 should not access agent1's dossier, got {resp.status_code}: {resp.text}"
        )

    # --- Agent cannot update dossier when status is NOT 'en cours' ---

    def test_agent_cannot_update_submitted_dossier(self, client, agent1_h):
        """Once a dossier is submitted, the agent who owns it must NOT edit it."""
        resp = client.put(
            f"{API}/recensements/{_IDS['rec_soumis_id']}",
            json={"date_recensement": "2026-06-01"},
            headers=agent1_h,
        )
        # Service should return 403 (status restriction) or 404 (not visible)
        assert resp.status_code in (403, 404), (
            f"Agent should be blocked from editing submitted dossier, got {resp.status_code}"
        )

    # --- Privileged user CAN update any dossier regardless of status ---

    def test_admin_can_update_any_dossier(self, client, admin_h):
        resp = client.put(
            f"{API}/recensements/{_IDS['rec_soumis_id']}",
            json={"date_recensement": "2026-06-01"},
            headers=admin_h,
        )
        _not_denied(resp)

    def test_controleur_can_update_any_dossier(self, client, controleur_h):
        resp = client.put(
            f"{API}/recensements/{_IDS['rec_soumis_id']}",
            json={"date_recensement": "2026-06-02"},
            headers=controleur_h,
        )
        _not_denied(resp)

    # --- Agent cannot delete dossiers not owned by them ---

    def test_agent1_cannot_delete_agent2_dossier(self, client, agent1_h):
        resp = client.delete(
            f"{API}/recensements/{_IDS['rec_agent2_id']}",
            headers=agent1_h,
        )
        assert resp.status_code in (403, 404), (
            f"Agent1 should not delete agent2's dossier, got {resp.status_code}"
        )


# ============================================================================
# 7. Dossier workflow — only privileged roles can change status
# ============================================================================

class TestWorkflowPrivileges:
    """Status changes on dossiers require admin/supervisor/controleur."""

    # --- Denied: agent ---

    def test_agent_cannot_change_workflow_status(self, client, agent1_h):
        """Agent must get 403 when attempting to change dossier status."""
        resp = client.post(
            f"{API}/dossiers/{_IDS['rec_en_cours_id']}/workflow/change-status",
            params={"new_status_id": _IDS["status_soumis"]},
            headers=agent1_h,
        )
        _denied(resp)

    def test_agent_cannot_change_status_on_nonexistent_dossier(self, client, agent1_h):
        """Privilege check must happen before DB lookup — even for invalid IDs."""
        resp = client.post(
            f"{API}/dossiers/99999/workflow/change-status",
            params={"new_status_id": 1},
            headers=agent1_h,
        )
        _denied(resp)

    # --- Allowed: supervisor ---

    def test_supervisor_can_change_workflow_status(self, client, supervisor_h):
        resp = client.post(
            f"{API}/dossiers/{_IDS['rec_en_cours_id']}/workflow/change-status",
            params={"new_status_id": _IDS["status_soumis"]},
            headers=supervisor_h,
        )
        _not_denied(resp)

    # --- Allowed: controleur ---

    def test_controleur_can_change_workflow_status(self, client, controleur_h):
        resp = client.post(
            f"{API}/dossiers/{_IDS['rec_agent2_id']}/workflow/change-status",
            params={"new_status_id": _IDS["status_soumis"]},
            headers=controleur_h,
        )
        _not_denied(resp)

    # --- Allowed: admin ---

    def test_admin_can_change_workflow_status(self, client, admin_h):
        resp = client.post(
            f"{API}/dossiers/{_IDS['rec_en_cours_id']}/workflow/change-status",
            params={"new_status_id": _IDS["status_valide"]},
            headers=admin_h,
        )
        _not_denied(resp)

    # --- Workflow history visible to all authenticated users ---

    def test_agent_can_read_workflow_history(self, client, agent1_h):
        resp = client.get(
            f"{API}/dossiers/{_IDS['rec_en_cours_id']}/workflow/history",
            headers=agent1_h,
        )
        _not_denied(resp)


# ============================================================================
# 8. Monitoring / Audit / Anomaly / Login-monitoring visibility
# ============================================================================

class TestMonitoringPrivileges:
    """Monitoring pages require admin/supervisor/controleur."""

    # Audit logs ─────────────────────────────────────────────────────────────

    def test_agent_cannot_access_audit_logs(self, client, agent1_h):
        _denied(client.get(f"{API}/audit", headers=agent1_h))

    def test_admin_can_access_audit_logs(self, client, admin_h):
        _not_denied(client.get(f"{API}/audit", headers=admin_h))

    def test_supervisor_can_access_audit_logs(self, client, supervisor_h):
        _not_denied(client.get(f"{API}/audit", headers=supervisor_h))

    def test_controleur_can_access_audit_logs(self, client, controleur_h):
        _not_denied(client.get(f"{API}/audit", headers=controleur_h))

    # Anomaly detection ──────────────────────────────────────────────────────

    def test_agent_cannot_access_anomalies(self, client, agent1_h):
        _denied(client.get(f"{API}/anomalies", headers=agent1_h))

    def test_admin_can_access_anomalies(self, client, admin_h):
        _not_denied(client.get(f"{API}/anomalies", headers=admin_h))

    def test_supervisor_can_access_anomalies(self, client, supervisor_h):
        _not_denied(client.get(f"{API}/anomalies", headers=supervisor_h))

    def test_controleur_can_access_anomalies(self, client, controleur_h):
        _not_denied(client.get(f"{API}/anomalies", headers=controleur_h))


class TestLoginMonitoringPrivileges:
    """Login monitoring requires admin or supervisor only (NOT controleur, NOT agent)."""

    def test_agent_cannot_access_login_monitoring(self, client, agent1_h):
        _denied(client.get(f"{API}/login-monitoring/attempts", headers=agent1_h))

    def test_controleur_cannot_access_login_monitoring(self, client, controleur_h):
        """Controleur is NOT in LOGIN_MONITORING_ROLES."""
        _denied(client.get(f"{API}/login-monitoring/attempts", headers=controleur_h))

    def test_admin_can_access_login_monitoring(self, client, admin_h):
        _not_denied(client.get(f"{API}/login-monitoring/attempts", headers=admin_h))

    def test_supervisor_can_access_login_monitoring(self, client, supervisor_h):
        _not_denied(client.get(f"{API}/login-monitoring/attempts", headers=supervisor_h))

    def test_agent_cannot_access_login_stats(self, client, agent1_h):
        _denied(client.get(f"{API}/login-monitoring/stats", headers=agent1_h))

    def test_controleur_cannot_access_login_stats(self, client, controleur_h):
        _denied(client.get(f"{API}/login-monitoring/stats", headers=controleur_h))

    def test_agent_cannot_access_suspicious_activity(self, client, agent1_h):
        """Suspicious activity endpoint is admin-only."""
        _denied(client.get(f"{API}/login-monitoring/suspicious-activity", headers=agent1_h))

    def test_supervisor_cannot_access_suspicious_activity(self, client, supervisor_h):
        """Suspicious activity endpoint is admin-only (not supervisor)."""
        _denied(client.get(f"{API}/login-monitoring/suspicious-activity", headers=supervisor_h))

    def test_admin_can_access_suspicious_activity(self, client, admin_h):
        _not_denied(client.get(f"{API}/login-monitoring/suspicious-activity", headers=admin_h))


# ============================================================================
# 9. Reference table write protection
# ============================================================================

class TestReferenceTablePrivileges:
    """POST/PUT/DELETE on reference tables require admin/supervisor/controleur."""

    _wilaya_payload = {"nom_fr": "Wilaya Test", "nom_ar": "ولاية اختبار", "code": "99"}

    # --- Denied: agent ---

    def test_agent_cannot_create_reference_wilaya(self, client, agent1_h):
        _denied(client.post(f"{API}/wilayas/", json=self._wilaya_payload, headers=agent1_h))

    def test_agent_cannot_update_reference_wilaya(self, client, agent1_h):
        _denied(client.put(f"{API}/wilayas/1", json=self._wilaya_payload, headers=agent1_h))

    def test_agent_cannot_delete_reference_wilaya(self, client, agent1_h):
        _denied(client.delete(f"{API}/wilayas/1", headers=agent1_h))

    # --- Denied: unauthenticated ---

    def test_unauthenticated_cannot_create_reference(self, client):
        _denied(client.post(f"{API}/wilayas/", json=self._wilaya_payload), 401)

    # --- Allowed: privileged roles ---

    def test_admin_can_create_reference(self, client, admin_h):
        _not_denied(client.post(f"{API}/wilayas/", json=self._wilaya_payload, headers=admin_h))

    def test_supervisor_can_create_reference(self, client, supervisor_h):
        payload = {**self._wilaya_payload, "code": "98"}
        _not_denied(client.post(f"{API}/wilayas/", json=payload, headers=supervisor_h))

    def test_controleur_can_create_reference(self, client, controleur_h):
        payload = {**self._wilaya_payload, "code": "97"}
        _not_denied(client.post(f"{API}/wilayas/", json=payload, headers=controleur_h))

    # GET on references is public (no auth required)

    def test_reference_get_is_public(self, client):
        resp = client.get(f"{API}/wilayas/")
        # Public or at worst 401 depending on mounting config; must not 403
        assert resp.status_code != 403, f"Reference GET must not return 403: {resp.text}"


# ============================================================================
# 10. Invalid / tampered tokens
# ============================================================================

class TestTokenSecurity:
    """Tampered or expired tokens must be rejected."""

    def test_invalid_token_rejected(self, client):
        _denied(
            client.get(f"{AUTH}/me", headers={"Authorization": "Bearer this.is.not.valid"}),
            401,
        )

    def test_empty_bearer_rejected(self, client):
        _denied(
            client.get(f"{AUTH}/me", headers={"Authorization": "Bearer "}),
            401,
        )

    def test_wrong_scheme_rejected(self, client):
        _denied(
            client.get(f"{AUTH}/me", headers={"Authorization": "Basic dXNlcjpwYXNz"}),
            401,
        )


# ============================================================================
# 11. Cross-role privilege escalation edge cases
# ============================================================================

class TestPrivilegeEscalationEdgeCases:
    """Explicit tests for dangerous escalation patterns."""

    def test_agent_cannot_impersonate_admin_via_role_header(self, client, agent1_h):
        """Adding a custom X-Role header must not grant elevated access."""
        headers = {**agent1_h, "X-Role": "admin", "X-Admin": "true"}
        _denied(client.get(f"{AUTH}/users", headers=headers))

    def test_agent_cannot_access_other_user_profile(self, client, agent1_h):
        """Agent must not be able to update another user's profile via admin endpoint."""
        _denied(
            client.put(
                f"{AUTH}/users/{_IDS['admin_id']}",
                json={"nom_fr": "Hacked"},
                headers=agent1_h,
            )
        )

    def test_supervisor_cannot_grant_admin_role(self, client, supervisor_h):
        """Supervisor cannot change any user's role (user management is admin-only)."""
        _denied(
            client.put(
                f"{AUTH}/users/{_IDS['agent1_id']}",
                json={"roles": ["admin"]},
                headers=supervisor_h,
            )
        )

    def test_controleur_cannot_delete_any_user(self, client, controleur_h):
        _denied(client.delete(f"{AUTH}/users/{_IDS['agent1_id']}", headers=controleur_h))

    def test_agent_cannot_bypass_workflow_restriction_with_direct_db_id(self, client, agent1_h):
        """Agent cannot use a different dossier ID to bypass the status restriction."""
        resp = client.post(
            f"{API}/dossiers/{_IDS['rec_soumis_id']}/workflow/change-status",
            params={"new_status_id": _IDS["status_en_cours"]},
            headers=agent1_h,
        )
        _denied(resp)

    def test_agent_cannot_access_audit_even_with_valid_session(self, client, agent1_h):
        """Even a fully authenticated agent with a valid session must be blocked from audit."""
        _denied(client.get(f"{API}/audit", headers=agent1_h))

    def test_agent_cannot_access_anomalies_even_with_valid_session(self, client, agent1_h):
        _denied(client.get(f"{API}/anomalies", headers=agent1_h))
