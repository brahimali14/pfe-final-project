from collections.abc import Generator

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.database import Base, get_db
from app.core.config import settings
from app.dependencies.auth import get_current_user
from app.dependencies import rate_limit
from app.models.auth.password_reset_tokens import PasswordResetToken
from app.models.auth.roles import Role
from app.models.auth.user_roles import UserRole
from app.models.auth.user_sessions import UserSession
from app.models.auth.users import User
from app.models.exploitants import Exploitant
from app.models.exploitations.blocks import Block
from app.models.exploitations.exploitations import Exploitation
from app.models.references.commune import Commune
from app.models.references.wilaya import Wilaya
from app.routers import auth_router, blocks_router, exploitants_router, exploitations_router
from app.services.auth_service import AuthService

OWNER_EMAIL = "owner@example.com"
OTHER_EMAIL = "other@example.com"
ADMIN_EMAIL = "admin@example.com"
PASSWORD = "CurrentPass#123"


@pytest.fixture(autouse=True)
def reset_rate_limit_buckets() -> Generator[None, None, None]:
    rate_limit._BUCKETS.clear()
    yield
    rate_limit._BUCKETS.clear()


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(
        bind=engine,
        tables=[
            User.__table__,
            Role.__table__,
            UserRole.__table__,
            UserSession.__table__,
            PasswordResetToken.__table__,
            Wilaya.__table__,
            Commune.__table__,
            Exploitant.__table__,
            Exploitation.__table__,
            Block.__table__,
        ],
    )

    db = TestingSessionLocal()
    try:
        role_admin = Role(name="admin", description_fr="Admin", description_ar="ادمين")
        role_agent = Role(name="agent", description_fr="Agent", description_ar="عون")
        db.add_all([role_admin, role_agent])
        db.flush()

        owner = User(
            nom_fr="Owner",
            prenom_fr="User",
            email=OWNER_EMAIL,
            password_hash=AuthService.get_password_hash(PASSWORD),
            status=True,
        )
        other = User(
            nom_fr="Other",
            prenom_fr="User",
            email=OTHER_EMAIL,
            password_hash=AuthService.get_password_hash(PASSWORD),
            status=True,
        )
        admin = User(
            nom_fr="Admin",
            prenom_fr="User",
            email=ADMIN_EMAIL,
            password_hash=AuthService.get_password_hash(PASSWORD),
            status=True,
        )
        db.add_all([owner, other, admin])
        db.flush()

        db.add_all(
            [
                UserRole(user_id=owner.id, role_id=role_agent.id),
                UserRole(user_id=other.id, role_id=role_agent.id),
                UserRole(user_id=admin.id, role_id=role_admin.id),
            ]
        )

        wilaya = Wilaya(code="01", nom_fr="Adrar")
        db.add(wilaya)
        db.flush()

        commune = Commune(wilaya_id=wilaya.id, nom_fr="Commune A")
        db.add(commune)
        db.flush()

        exploitant = Exploitant(
            nom_fr="Exploitant Owner",
            prenom_fr="One",
            created_by_user_id=owner.id,
        )
        db.add(exploitant)
        db.flush()

        exploitation = Exploitation(
            exploitant_id=exploitant.id,
            commune_id=commune.id,
            nom_exploitation_fr="Exploitation Owner",
            created_by_user_id=owner.id,
        )
        db.add(exploitation)
        db.flush()

        block = Block(
            exploitation_id=exploitation.id,
            superficie=12.5,
            created_by_user_id=owner.id,
        )
        db.add(block)
        db.commit()

        yield db
    finally:
        db.close()
        Base.metadata.drop_all(
            bind=engine,
            tables=[
                Block.__table__,
                Exploitation.__table__,
                Exploitant.__table__,
                Commune.__table__,
                Wilaya.__table__,
                UserRole.__table__,
                PasswordResetToken.__table__,
                UserSession.__table__,
                Role.__table__,
                User.__table__,
            ],
        )


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    app = FastAPI()
    app.include_router(auth_router.router, prefix=settings.API_PREFIX)
    app.include_router(
        exploitants_router.router,
        prefix=settings.API_PREFIX,
        dependencies=[Depends(get_current_user)],
    )
    app.include_router(
        exploitations_router.router,
        prefix=settings.API_PREFIX,
        dependencies=[Depends(get_current_user)],
    )
    app.include_router(
        blocks_router.router,
        prefix=settings.API_PREFIX,
        dependencies=[Depends(get_current_user)],
    )

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def login(client: TestClient, email: str) -> dict:
    response = client.post(
        f"{settings.API_PREFIX}/auth/login",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 200
    return response.json()


def auth_header(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def test_owner_can_list_own_entities(client: TestClient):
    token = login(client, OWNER_EMAIL)["access_token"]

    exploitants = client.get(f"{settings.API_PREFIX}/exploitants/", headers=auth_header(token))
    exploitations = client.get(f"{settings.API_PREFIX}/exploitations/", headers=auth_header(token))
    blocks = client.get(f"{settings.API_PREFIX}/blocks/", headers=auth_header(token))

    assert exploitants.status_code == 200
    assert exploitations.status_code == 200
    assert blocks.status_code == 200
    assert len(exploitants.json()) == 1
    assert len(exploitations.json()) == 1
    assert len(blocks.json()) == 1


def test_non_owner_cannot_get_foreign_exploitant(client: TestClient):
    owner_token = login(client, OWNER_EMAIL)["access_token"]
    other_token = login(client, OTHER_EMAIL)["access_token"]

    owner_list = client.get(f"{settings.API_PREFIX}/exploitants/", headers=auth_header(owner_token))
    exploitant_id = owner_list.json()[0]["id"]

    forbidden_view = client.get(
        f"{settings.API_PREFIX}/exploitants/{exploitant_id}",
        headers=auth_header(other_token),
    )
    assert forbidden_view.status_code == 404


def test_non_owner_cannot_create_exploitation_for_foreign_exploitant(client: TestClient):
    owner_token = login(client, OWNER_EMAIL)["access_token"]
    other_token = login(client, OTHER_EMAIL)["access_token"]

    exploitant_id = client.get(
        f"{settings.API_PREFIX}/exploitants/",
        headers=auth_header(owner_token),
    ).json()[0]["id"]

    payload = {
        "exploitant_id": exploitant_id,
        "commune_id": 1,
        "nom_exploitation_fr": "Forbidden exploitation",
    }
    response = client.post(
        f"{settings.API_PREFIX}/exploitations/",
        headers=auth_header(other_token),
        json=payload,
    )
    assert response.status_code == 403


def test_create_exploitation_with_unknown_commune_returns_400(client: TestClient):
    token = login(client, OWNER_EMAIL)["access_token"]
    exploitant_id = client.get(
        f"{settings.API_PREFIX}/exploitants/",
        headers=auth_header(token),
    ).json()[0]["id"]

    payload = {
        "exploitant_id": exploitant_id,
        "commune_id": 9999,
        "nom_exploitation_fr": "Bad commune",
    }
    response = client.post(
        f"{settings.API_PREFIX}/exploitations/",
        headers=auth_header(token),
        json=payload,
    )
    assert response.status_code == 400


def test_non_owner_cannot_create_block_on_foreign_exploitation(client: TestClient):
    owner_token = login(client, OWNER_EMAIL)["access_token"]
    other_token = login(client, OTHER_EMAIL)["access_token"]

    exploitation_id = client.get(
        f"{settings.API_PREFIX}/exploitations/",
        headers=auth_header(owner_token),
    ).json()[0]["id"]

    response = client.post(
        f"{settings.API_PREFIX}/blocks/",
        headers=auth_header(other_token),
        json={"exploitation_id": exploitation_id, "superficie": 5.25},
    )
    assert response.status_code == 403


def test_non_owner_cannot_update_foreign_block(client: TestClient):
    owner_token = login(client, OWNER_EMAIL)["access_token"]
    other_token = login(client, OTHER_EMAIL)["access_token"]

    block_id = client.get(
        f"{settings.API_PREFIX}/blocks/",
        headers=auth_header(owner_token),
    ).json()[0]["id"]

    response = client.put(
        f"{settings.API_PREFIX}/blocks/{block_id}",
        headers=auth_header(other_token),
        json={"superficie": 99.0},
    )
    assert response.status_code == 404


def test_admin_can_read_owner_data(client: TestClient):
    admin_token = login(client, ADMIN_EMAIL)["access_token"]

    exploitants = client.get(f"{settings.API_PREFIX}/exploitants/", headers=auth_header(admin_token))
    exploitations = client.get(f"{settings.API_PREFIX}/exploitations/", headers=auth_header(admin_token))
    blocks = client.get(f"{settings.API_PREFIX}/blocks/", headers=auth_header(admin_token))

    assert exploitants.status_code == 200
    assert exploitations.status_code == 200
    assert blocks.status_code == 200
    assert len(exploitants.json()) == 1
    assert len(exploitations.json()) == 1
    assert len(blocks.json()) == 1


def test_non_owner_cannot_delete_foreign_exploitation(client: TestClient):
    owner_token = login(client, OWNER_EMAIL)["access_token"]
    other_token = login(client, OTHER_EMAIL)["access_token"]

    exploitation_id = client.get(
        f"{settings.API_PREFIX}/exploitations/",
        headers=auth_header(owner_token),
    ).json()[0]["id"]

    response = client.delete(
        f"{settings.API_PREFIX}/exploitations/{exploitation_id}",
        headers=auth_header(other_token),
    )
    assert response.status_code == 404
