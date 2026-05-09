from collections.abc import Generator
from datetime import date
from decimal import Decimal

import psycopg2
import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.database import Base
from app.core.config import settings
from app.models.auth.roles import Role
from app.models.auth.user_roles import UserRole
from app.models.auth.users import User
from app.models.exploitants import Exploitant
from app.models.exploitations.exploitations import Exploitation
from app.models.recensements.dossier_workflow import DossierWorkflowTransition
from app.models.recensements.recensement import Recensement, RecensementCampagne
from app.models.references.commune import Commune
from app.models.references.recensement_status import RecensementStatus
from app.models.references.wilaya import Wilaya
from app.schemas.auth.auth_schema import AdminUserUpdateRequest, RegisterRequest
from app.schemas.exploitants import ExploitantCreate
from app.schemas.exploitations.exploitations import ExploitationCreate
from app.schemas.recensements.eau_schema import IrrigationCreate
from app.services.auth_service import AuthService
from app.services.dossier_workflow_service import DossierWorkflowService


def _postgres_dsn() -> str:
    return settings.DATABASE_URL.replace("+psycopg2", "")


@pytest.fixture()
def sqlite_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(
        bind=engine,
        tables=[
            Role.__table__,
            User.__table__,
            UserRole.__table__,
            Wilaya.__table__,
            Commune.__table__,
            Exploitant.__table__,
            Exploitation.__table__,
            RecensementCampagne.__table__,
            RecensementStatus.__table__,
            Recensement.__table__,
            DossierWorkflowTransition.__table__,
        ],
    )

    db = testing_session_local()
    try:
        roles = [
            Role(name="admin", description_fr="Admin"),
            Role(name="supervisor", description_fr="Supervisor"),
            Role(name="controleur", description_fr="Controleur"),
            Role(name="agent", description_fr="Agent"),
        ]
        db.add_all(roles)
        db.flush()

        admin = User(
            nom_fr="Admin",
            prenom_fr="User",
            email="admin.phasep1@example.com",
            password_hash=AuthService.get_password_hash("AdminPass#123"),
            status=True,
        )
        agent = User(
            nom_fr="Agent",
            prenom_fr="User",
            email="agent.phasep1@example.com",
            password_hash=AuthService.get_password_hash("AgentPass#123"),
            status=True,
        )
        reviewer = User(
            nom_fr="Reviewer",
            prenom_fr="User",
            email="reviewer.phasep1@example.com",
            password_hash=AuthService.get_password_hash("ReviewerPass#123"),
            status=True,
        )
        db.add_all([admin, agent, reviewer])
        db.flush()

        role_by_name = {role.name: role.id for role in roles}
        db.add_all(
            [
                UserRole(user_id=admin.id, role_id=role_by_name["admin"]),
                UserRole(user_id=agent.id, role_id=role_by_name["agent"]),
                UserRole(user_id=reviewer.id, role_id=role_by_name["supervisor"]),
            ]
        )

        wilaya = Wilaya(code="01", nom_fr="Adrar")
        db.add(wilaya)
        db.flush()

        commune = Commune(wilaya_id=wilaya.id, nom_fr="Commune A")
        db.add(commune)
        db.flush()

        exploitant = Exploitant(
            nom_fr="Exploitant",
            prenom_fr="Owner",
            created_by_user_id=agent.id,
        )
        db.add(exploitant)
        db.flush()

        exploitation = Exploitation(
            exploitant_id=exploitant.id,
            commune_id=commune.id,
            nom_exploitation_fr="Exploitation A",
            created_by_user_id=agent.id,
            superficie_batie=Decimal("20.00"),
            superficie_non_batie=Decimal("15.00"),
        )
        db.add(exploitation)
        db.flush()

        campagne = RecensementCampagne(
            nom_fr="Campagne Test",
            annee=2026,
            date_debut=date(2026, 1, 1),
            date_fin=date(2026, 12, 31),
            statut="active",
            created_by_user_id=admin.id,
        )
        db.add(campagne)
        db.flush()

        db.add_all(
            [
                RecensementStatus(id=1, nom_fr="En cours"),
                RecensementStatus(id=2, nom_fr="Recensé"),
                RecensementStatus(id=3, nom_fr="Contrôlé"),
                RecensementStatus(id=4, nom_fr="Validé"),
                RecensementStatus(id=5, nom_fr="Rejeté"),
            ]
        )
        db.flush()

        recensement = Recensement(
            campagne_id=campagne.id,
            exploitation_id=exploitation.id,
            recenseur_id=agent.id,
            controleur_id=reviewer.id,
            date_recensement=date(2026, 3, 1),
            status_id=3,
        )
        db.add(recensement)
        db.commit()
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(
            bind=engine,
            tables=[
                DossierWorkflowTransition.__table__,
                Recensement.__table__,
                RecensementStatus.__table__,
                RecensementCampagne.__table__,
                Exploitation.__table__,
                Exploitant.__table__,
                Commune.__table__,
                Wilaya.__table__,
                UserRole.__table__,
                User.__table__,
                Role.__table__,
            ],
        )


def test_exploitant_schema_rejects_invalid_nin_and_nis() -> None:
    with pytest.raises(ValidationError):
        ExploitantCreate(
            nom_fr="Nom",
            prenom_fr="Prenom",
            nin="123",
            nis="12345",
        )


def test_exploitation_schema_rejects_invalid_latitude() -> None:
    with pytest.raises(ValidationError):
        ExploitationCreate(
            exploitant_id=1,
            commune_id=1,
            latitude=Decimal("95"),
        )


def test_irrigation_schema_rejects_negative_surface() -> None:
    with pytest.raises(ValidationError):
        IrrigationCreate(recensement_id=1, mode_irrigation_id=1, surface=Decimal("-1"))


def test_auth_service_create_user_accepts_controleur_role(sqlite_session: Session) -> None:
    payload = RegisterRequest(
        nom_fr="Controleur",
        prenom_fr="New",
        email="controleur.new@example.com",
        password="ControlPass#123",
        roles=["controleur"],
    )

    user = AuthService.create_user(sqlite_session, payload)
    roles = AuthService.get_user_roles(sqlite_session, user.id)

    assert "controleur" in {role.lower() for role in roles}


def test_auth_service_update_user_can_assign_controleur_role(sqlite_session: Session) -> None:
    user = sqlite_session.query(User).filter(User.email == "agent.phasep1@example.com").first()
    assert user is not None

    payload = AdminUserUpdateRequest(roles=["agent", "controleur"])
    updated = AuthService.update_user_admin(sqlite_session, user.id, payload)
    roles = AuthService.get_user_roles(sqlite_session, updated.id)

    assert {role.lower() for role in roles} == {"agent", "controleur"}


def test_workflow_rejection_requires_notes(sqlite_session: Session) -> None:
    recensement = sqlite_session.query(Recensement).first()
    reviewer = sqlite_session.query(User).filter(User.email == "reviewer.phasep1@example.com").first()
    assert recensement is not None and reviewer is not None

    with pytest.raises(HTTPException) as exc_info:
        DossierWorkflowService.change_status(
            sqlite_session,
            recensement_id=recensement.id,
            new_status_id=5,
            user_id=reviewer.id,
            notes=None,
        )

    assert exc_info.value.status_code == 400
    assert "notes" in str(exc_info.value.detail).lower()


def test_workflow_rejection_with_notes_succeeds(sqlite_session: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    recensement = sqlite_session.query(Recensement).first()
    reviewer = sqlite_session.query(User).filter(User.email == "reviewer.phasep1@example.com").first()
    assert recensement is not None and reviewer is not None

    from app.services import audit_service

    monkeypatch.setattr(audit_service.AuditService, "log_mutation", lambda **kwargs: None)

    transition = DossierWorkflowService.change_status(
        sqlite_session,
        recensement_id=recensement.id,
        new_status_id=5,
        user_id=reviewer.id,
        notes="Données incomplètes",
    )

    sqlite_session.refresh(recensement)
    assert transition.to_status_id == 5
    assert recensement.status_id == 5


def test_postgres_check_constraint_rejects_negative_block_surface() -> None:
    conn = psycopg2.connect(_postgres_dsn())
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM exploitations ORDER BY id LIMIT 1")
        exploitation_id = cur.fetchone()[0]

        with pytest.raises(psycopg2.Error):
            cur.execute(
                "INSERT INTO blocks (exploitation_id, superficie) VALUES (%s, %s)",
                (exploitation_id, Decimal("-1")),
            )
            conn.commit()
        conn.rollback()
    finally:
        conn.close()


def test_postgres_trigger_rejects_block_surface_over_derived_total() -> None:
    conn = psycopg2.connect(_postgres_dsn())
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT
                e.id,
                (COALESCE(e.superficie_batie, 0) + COALESCE(e.superficie_non_batie, 0)) AS derived_total,
                COALESCE(SUM(COALESCE(b.superficie, 0)), 0) AS blocks_total
            FROM exploitations e
            LEFT JOIN blocks b ON b.exploitation_id = e.id
            GROUP BY e.id, e.superficie_batie, e.superficie_non_batie
            ORDER BY e.id
            LIMIT 1
            """
        )
        exploitation_id, derived_total, blocks_total = cur.fetchone()
        overflow_surface = max(Decimal("1"), Decimal(str(derived_total)) - Decimal(str(blocks_total)) + Decimal("1"))

        with pytest.raises(psycopg2.Error):
            cur.execute(
                "INSERT INTO blocks (exploitation_id, superficie) VALUES (%s, %s)",
                (exploitation_id, overflow_surface),
            )
            conn.commit()
        conn.rollback()
    finally:
        conn.close()