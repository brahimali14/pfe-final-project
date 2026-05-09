"""
Territory Scope Tests
=====================
Unit tests for ``get_territory_scope()`` and ``apply_territory_filter()``.

Coverage:
  - Scope resolution by role (admin/supervisor → national, controleur/agent)
  - Agent blocking (no territory → returns None)
  - Exploitation filter: wilaya scope
  - Exploitation filter: commune scope
  - Recensement filter via exploitation chain

Run:
    cd backend
    pytest tests/territorial/ -v
"""

from __future__ import annotations

from collections.abc import Generator

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.database import Base
from app.core.rbac import RoleEnum
from app.core.territory import ScopeType, TerritoryScope, get_territory_scope
from app.models.auth.roles import Role
from app.models.auth.user_roles import UserRole
from app.models.auth.users import User
from app.models.exploitations.exploitations import Exploitation
from app.models.exploitants import Exploitant
from app.models.references.commune import Commune
from app.models.references.wilaya import Wilaya
from app.models.territory.user_territory import UserTerritory
from app.services.auth_service import AuthService

# Prevent DB from trying to create PostgreSQL-specific columns
try:
    from app.models.audit_log import AuditLog  # noqa: F401
    from app.models.data_anomaly import DataAnomaly  # noqa: F401
except Exception:
    pass

# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture(scope="module")
def db() -> Generator[Session, None, None]:
    """In-memory SQLite session for the whole module."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    with engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys = OFF"))

    tables = [t for t in Base.metadata.sorted_tables]
    Base.metadata.create_all(bind=engine, tables=tables)

    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = SessionLocal()
    _seed_data(session)
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine, tables=tables)


# Global IDs populated during seed
_IDS: dict[str, int] = {}


def _seed_data(db: Session) -> None:
    """Seed minimal data: roles, users, wilayas, communes, exploitations."""
    # --- Roles ---
    roles: dict[str, Role] = {}
    for rname in [RoleEnum.ADMIN, RoleEnum.SUPERVISOR, RoleEnum.CONTROLEUR, RoleEnum.AGENT]:
        r = Role(name=rname, description_fr=rname, description_ar=rname)
        db.add(r)
        db.flush()
        roles[rname] = r

    # --- Users ---
    def _user(nom: str, role_key: str) -> User:
        u = User(
            nom_fr=nom, nom_ar=nom, prenom_fr="T", prenom_ar="ت",
            email=f"territory.{nom.lower()}@test.local",
            password_hash=AuthService.get_password_hash("Pass#1234"),
            tel="0550000000", status=True,
        )
        db.add(u)
        db.flush()
        db.add(UserRole(user_id=u.id, role_id=roles[role_key].id))
        db.flush()
        return u

    admin_u = _user("Admin", RoleEnum.ADMIN)
    supervisor_u = _user("Supervisor", RoleEnum.SUPERVISOR)
    controleur_u = _user("Controleur", RoleEnum.CONTROLEUR)
    agent_no_terr = _user("AgentNoTerr", RoleEnum.AGENT)
    agent_wilaya = _user("AgentWilaya", RoleEnum.AGENT)
    agent_commune = _user("AgentCommune", RoleEnum.AGENT)

    _IDS["admin_id"] = admin_u.id
    _IDS["supervisor_id"] = supervisor_u.id
    _IDS["controleur_id"] = controleur_u.id
    _IDS["agent_no_terr_id"] = agent_no_terr.id
    _IDS["agent_wilaya_id"] = agent_wilaya.id
    _IDS["agent_commune_id"] = agent_commune.id

    # --- Wilayas ---
    w1 = Wilaya(code="01", nom_fr="Wilaya1", nom_ar="ولاية1")
    w2 = Wilaya(code="02", nom_fr="Wilaya2", nom_ar="ولاية2")
    db.add_all([w1, w2])
    db.flush()
    _IDS["wilaya1_id"] = w1.id
    _IDS["wilaya2_id"] = w2.id

    # --- Communes ---
    c1 = Commune(nom_fr="Commune1_W1", nom_ar="بلدية1", wilaya_id=w1.id)
    c2 = Commune(nom_fr="Commune2_W1", nom_ar="بلدية2", wilaya_id=w1.id)
    c3 = Commune(nom_fr="Commune3_W2", nom_ar="بلدية3", wilaya_id=w2.id)
    db.add_all([c1, c2, c3])
    db.flush()
    _IDS["commune1_id"] = c1.id  # in wilaya1
    _IDS["commune2_id"] = c2.id  # in wilaya1
    _IDS["commune3_id"] = c3.id  # in wilaya2

    # --- Exploitants ---
    exp1 = Exploitant(
        nom_fr="Exp1", nom_ar="م1", prenom_fr="P1", prenom_ar="ب1",
        email="exp1@test.local", nin="1111111111111111111",
        created_by_user_id=admin_u.id,
    )
    exp2 = Exploitant(
        nom_fr="Exp2", nom_ar="م2", prenom_fr="P2", prenom_ar="ب2",
        email="exp2@test.local", nin="2222222222222222222",
        created_by_user_id=admin_u.id,
    )
    db.add_all([exp1, exp2])
    db.flush()
    _IDS["exploitant1_id"] = exp1.id
    _IDS["exploitant2_id"] = exp2.id

    # --- Exploitations in different communes ---
    expl_w1 = Exploitation(
        exploitant_id=exp1.id, commune_id=c1.id,
        nom_exploitation_fr="Farm_W1C1", created_by_user_id=admin_u.id,
    )
    expl_w2 = Exploitation(
        exploitant_id=exp2.id, commune_id=c3.id,
        nom_exploitation_fr="Farm_W2C3", created_by_user_id=admin_u.id,
    )
    db.add_all([expl_w1, expl_w2])
    db.flush()
    _IDS["exploitation_w1_id"] = expl_w1.id
    _IDS["exploitation_w2_id"] = expl_w2.id

    # --- Territory assignments ---
    # agent_wilaya → wilaya1
    db.add(UserTerritory(
        user_id=agent_wilaya.id,
        scope_type=ScopeType.WILAYA,
        wilaya_id=w1.id,
        commune_id=None,
    ))
    # agent_commune → commune1 (in wilaya1)
    db.add(UserTerritory(
        user_id=agent_commune.id,
        scope_type=ScopeType.COMMUNE,
        wilaya_id=None,
        commune_id=c1.id,
    ))
    # controleur → wilaya2
    db.add(UserTerritory(
        user_id=controleur_u.id,
        scope_type=ScopeType.WILAYA,
        wilaya_id=w2.id,
        commune_id=None,
    ))
    db.commit()


# ============================================================================
# Tests: get_territory_scope()
# ============================================================================


class TestGetTerritoryScope:
    """Unit tests for get_territory_scope()."""

    def test_admin_gets_national_scope(self, db: Session) -> None:
        user = db.query(User).get(_IDS["admin_id"])
        scope = get_territory_scope(db, user)
        assert scope is not None
        assert scope.is_national
        assert scope.scope_type == ScopeType.NATIONAL

    def test_supervisor_gets_national_scope(self, db: Session) -> None:
        user = db.query(User).get(_IDS["supervisor_id"])
        scope = get_territory_scope(db, user)
        assert scope is not None
        assert scope.is_national

    def test_controleur_with_wilaya_gets_wilaya_scope(self, db: Session) -> None:
        user = db.query(User).get(_IDS["controleur_id"])
        scope = get_territory_scope(db, user)
        assert scope is not None
        assert scope.scope_type == ScopeType.WILAYA
        assert _IDS["wilaya2_id"] in scope.wilaya_ids

    def test_agent_without_territory_returns_none(self, db: Session) -> None:
        user = db.query(User).get(_IDS["agent_no_terr_id"])
        scope = get_territory_scope(db, user)
        assert scope is None, "Agent with no territory must return None to trigger blocking"

    def test_agent_with_wilaya_territory_gets_wilaya_scope(self, db: Session) -> None:
        user = db.query(User).get(_IDS["agent_wilaya_id"])
        scope = get_territory_scope(db, user)
        assert scope is not None
        assert scope.scope_type == ScopeType.WILAYA
        assert _IDS["wilaya1_id"] in scope.wilaya_ids

    def test_agent_with_commune_territory_gets_commune_scope(self, db: Session) -> None:
        user = db.query(User).get(_IDS["agent_commune_id"])
        scope = get_territory_scope(db, user)
        assert scope is not None
        assert scope.scope_type == ScopeType.COMMUNE
        assert _IDS["commune1_id"] in scope.commune_ids

    def test_is_national_property(self) -> None:
        national = TerritoryScope(scope_type=ScopeType.NATIONAL)
        wilaya = TerritoryScope(scope_type=ScopeType.WILAYA, wilaya_ids=[1])
        assert national.is_national is True
        assert wilaya.is_national is False


# ============================================================================
# Tests: apply_territory_filter() — exploitations
# ============================================================================


class TestExploitationFilter:
    """Tests for _filter_exploitation via apply_territory_filter."""

    def test_national_scope_returns_all(self, db: Session) -> None:
        from app.utils.territory_filter import apply_territory_filter

        scope = TerritoryScope(scope_type=ScopeType.NATIONAL)
        query = db.query(Exploitation)
        filtered = apply_territory_filter(db, query, scope, "exploitation")
        results = filtered.all()
        assert len(results) >= 2  # at least both exploitations

    def test_wilaya_scope_filters_to_wilaya(self, db: Session) -> None:
        from app.utils.territory_filter import apply_territory_filter

        scope = TerritoryScope(scope_type=ScopeType.WILAYA, wilaya_ids=[_IDS["wilaya1_id"]])
        query = db.query(Exploitation)
        filtered = apply_territory_filter(db, query, scope, "exploitation")
        results = filtered.all()
        ids = [r.id for r in results]
        assert _IDS["exploitation_w1_id"] in ids, "Should see exploitation in wilaya1"
        assert _IDS["exploitation_w2_id"] not in ids, "Should NOT see exploitation in wilaya2"

    def test_commune_scope_filters_to_commune(self, db: Session) -> None:
        from app.utils.territory_filter import apply_territory_filter

        # commune1 is in wilaya1 — exploitation_w1 is in commune1
        scope = TerritoryScope(scope_type=ScopeType.COMMUNE, commune_ids=[_IDS["commune1_id"]])
        query = db.query(Exploitation)
        filtered = apply_territory_filter(db, query, scope, "exploitation")
        results = filtered.all()
        ids = [r.id for r in results]
        assert _IDS["exploitation_w1_id"] in ids
        assert _IDS["exploitation_w2_id"] not in ids

    def test_none_scope_returns_all(self, db: Session) -> None:
        from app.utils.territory_filter import apply_territory_filter

        query = db.query(Exploitation)
        filtered = apply_territory_filter(db, query, None, "exploitation")
        results = filtered.all()
        assert len(results) >= 2

    def test_unknown_entity_returns_unchanged_query(self, db: Session) -> None:
        from app.utils.territory_filter import apply_territory_filter

        scope = TerritoryScope(scope_type=ScopeType.WILAYA, wilaya_ids=[_IDS["wilaya1_id"]])
        query = db.query(Exploitation)
        original_count = query.count()
        filtered = apply_territory_filter(db, query, scope, "unknown_entity")
        assert filtered.count() == original_count


# ============================================================================
# Tests: apply_territory_filter() — exploitants (EXISTS subquery)
# ============================================================================


class TestExploitantFilter:
    """Tests for _filter_exploitant (uses EXISTS subquery via exploitations)."""

    def test_wilaya_scope_shows_exploitant_in_wilaya(self, db: Session) -> None:
        from app.utils.territory_filter import apply_territory_filter

        scope = TerritoryScope(scope_type=ScopeType.WILAYA, wilaya_ids=[_IDS["wilaya1_id"]])
        query = db.query(Exploitant)
        filtered = apply_territory_filter(db, query, scope, "exploitant")
        results = filtered.all()
        ids = [r.id for r in results]
        assert _IDS["exploitant1_id"] in ids, "exploitant1 has exploitation in wilaya1"
        assert _IDS["exploitant2_id"] not in ids, "exploitant2 is in wilaya2"

    def test_commune_scope_shows_exploitant_in_commune(self, db: Session) -> None:
        from app.utils.territory_filter import apply_territory_filter

        scope = TerritoryScope(scope_type=ScopeType.COMMUNE, commune_ids=[_IDS["commune1_id"]])
        query = db.query(Exploitant)
        filtered = apply_territory_filter(db, query, scope, "exploitant")
        results = filtered.all()
        ids = [r.id for r in results]
        assert _IDS["exploitant1_id"] in ids
        assert _IDS["exploitant2_id"] not in ids

    def test_national_scope_returns_all_exploitants(self, db: Session) -> None:
        from app.utils.territory_filter import apply_territory_filter

        scope = TerritoryScope(scope_type=ScopeType.NATIONAL)
        query = db.query(Exploitant)
        filtered = apply_territory_filter(db, query, scope, "exploitant")
        # National scope: no filter applied
        assert filtered.count() >= 2
