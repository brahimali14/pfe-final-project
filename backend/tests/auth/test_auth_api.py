import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.dependencies import rate_limit
from app.models.auth.password_reset_tokens import PasswordResetToken
from app.models.auth.users import User


TEST_EMAIL = "auth.test@example.com"
TEST_PASSWORD = "CurrentPass#123"
NEW_PASSWORD = "NewStrongPass#123"
WEAK_PASSWORD = "weak"
AUTH_BASE = f"{settings.API_PREFIX}/auth"


def login(client: TestClient, email: str = TEST_EMAIL, password: str = TEST_PASSWORD) -> dict:
    response = client.post(
        f"{AUTH_BASE}/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return response.json()


def auth_header(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def test_login_returns_access_and_refresh_tokens(client: TestClient):
    payload = login(client)

    assert "access_token" in payload
    assert "refresh_token" in payload
    assert payload["token_type"] == "bearer"
    assert payload["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    assert payload["refresh_expires_in"] == settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    assert payload["session_id"]


def test_refresh_rotates_token_and_invalidates_old_refresh(client: TestClient):
    login_payload = login(client)
    refresh_token_1 = login_payload["refresh_token"]

    refreshed = client.post(f"{AUTH_BASE}/refresh", json={"refresh_token": refresh_token_1})
    assert refreshed.status_code == 200
    refresh_token_2 = refreshed.json()["refresh_token"]
    assert refresh_token_2 != refresh_token_1

    old_refresh_attempt = client.post(f"{AUTH_BASE}/refresh", json={"refresh_token": refresh_token_1})
    assert old_refresh_attempt.status_code == 401


def test_logout_revokes_active_session(client: TestClient):
    tokens = login(client)
    access_token = tokens["access_token"]

    me_before = client.get(f"{AUTH_BASE}/me", headers=auth_header(access_token))
    assert me_before.status_code == 200

    logout_response = client.post(f"{AUTH_BASE}/logout", headers=auth_header(access_token))
    assert logout_response.status_code == 200

    me_after = client.get(f"{AUTH_BASE}/me", headers=auth_header(access_token))
    assert me_after.status_code == 401


def test_forgot_and_reset_password_flow(client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch):
    fixed_reset_token = "fixed-reset-token-12345"
    monkeypatch.setattr("app.services.auth_service.AuthService._generate_secure_token", lambda: fixed_reset_token)

    forgot = client.post(f"{AUTH_BASE}/forgot-password", json={"email": TEST_EMAIL})
    assert forgot.status_code == 200

    stored = db_session.query(PasswordResetToken).first()
    assert stored is not None

    weak_reset = client.post(
        f"{AUTH_BASE}/reset-password",
        json={"token": fixed_reset_token, "new_password": WEAK_PASSWORD},
    )
    assert weak_reset.status_code == 400
    weak_detail = weak_reset.json()["detail"]
    assert weak_detail["message"] == "Password policy validation failed"

    strong_reset = client.post(
        f"{AUTH_BASE}/reset-password",
        json={"token": fixed_reset_token, "new_password": NEW_PASSWORD},
    )
    assert strong_reset.status_code == 200

    old_login = client.post(f"{AUTH_BASE}/login", json={"email": TEST_EMAIL, "password": TEST_PASSWORD})
    assert old_login.status_code == 401

    new_login = client.post(f"{AUTH_BASE}/login", json={"email": TEST_EMAIL, "password": NEW_PASSWORD})
    assert new_login.status_code == 200


def test_change_password_enforces_policy_and_updates_password(client: TestClient, db_session: Session):
    tokens = login(client)
    access_token = tokens["access_token"]

    weak_change = client.post(
        f"{AUTH_BASE}/change-password",
        headers=auth_header(access_token),
        json={"current_password": TEST_PASSWORD, "new_password": WEAK_PASSWORD},
    )
    assert weak_change.status_code == 400

    valid_change = client.post(
        f"{AUTH_BASE}/change-password",
        headers=auth_header(access_token),
        json={"current_password": TEST_PASSWORD, "new_password": NEW_PASSWORD},
    )
    assert valid_change.status_code == 200

    old_login = client.post(f"{AUTH_BASE}/login", json={"email": TEST_EMAIL, "password": TEST_PASSWORD})
    assert old_login.status_code == 401

    new_login = client.post(f"{AUTH_BASE}/login", json={"email": TEST_EMAIL, "password": NEW_PASSWORD})
    assert new_login.status_code == 200


def test_login_rate_limit_returns_429(client: TestClient):
    for _ in range(settings.AUTH_LOGIN_RATE_LIMIT_COUNT):
        bad_login = client.post(f"{AUTH_BASE}/login", json={"email": TEST_EMAIL, "password": "wrong-pass"})
        assert bad_login.status_code == 401

    blocked = client.post(f"{AUTH_BASE}/login", json={"email": TEST_EMAIL, "password": "wrong-pass"})
    assert blocked.status_code == 429


def test_change_password_rejects_same_as_current(client: TestClient, db_session: Session):
    tokens = login(client)
    access_token = tokens["access_token"]

    same_password = client.post(
        f"{AUTH_BASE}/change-password",
        headers=auth_header(access_token),
        json={"current_password": TEST_PASSWORD, "new_password": TEST_PASSWORD},
    )
    assert same_password.status_code == 400


def test_forgot_password_does_not_reveal_user_existence(client: TestClient):
    known = client.post(f"{AUTH_BASE}/forgot-password", json={"email": TEST_EMAIL})
    unknown = client.post(f"{AUTH_BASE}/forgot-password", json={"email": "unknown@example.com"})

    assert known.status_code == 200
    assert unknown.status_code == 200
    assert known.json() == unknown.json()
