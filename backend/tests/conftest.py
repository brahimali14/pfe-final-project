from collections.abc import Generator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.database import Base, get_db
from app.core.config import settings
from app.dependencies import rate_limit
from app.models.auth.password_reset_tokens import PasswordResetToken
from app.models.auth.roles import Role
from app.models.auth.user_roles import UserRole
from app.models.auth.user_sessions import UserSession
from app.models.auth.users import User
from app.routers import auth_router
from app.services.auth_service import AuthService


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
        ],
    )

    db = TestingSessionLocal()
    try:
        role = Role(name="admin", description_fr="Admin", description_ar="ادمين")
        db.add(role)
        db.flush()

        user = User(
            nom_fr="Test",
            nom_ar="اختبار",
            prenom_fr="User",
            prenom_ar="مستخدم",
            email="auth.test@example.com",
            password_hash=AuthService.get_password_hash("CurrentPass#123"),
            tel="0550000000",
            status=True,
        )
        db.add(user)
        db.flush()

        db.add(UserRole(user_id=user.id, role_id=role.id))
        db.commit()
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(
            bind=engine,
            tables=[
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

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
