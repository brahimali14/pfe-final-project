import hashlib
import logging
import re
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from typing import Any
from uuid import uuid4

from fastapi import HTTPException, status
import jwt
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext  # type: ignore
from passlib.exc import UnknownHashError  # type: ignore
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.auth.password_reset_tokens import PasswordResetToken
from app.models.auth.roles import Role
from app.models.auth.user_roles import UserRole
from app.models.auth.user_sessions import UserSession
from app.models.auth.users import User

logger = logging.getLogger(__name__)


COMMON_WEAK_PASSWORDS = {
    "password",
    "password123",
    "123456",
    "12345678",
    "qwerty",
    "qwerty123",
    "admin",
    "admin123",
    "welcome",
    "letmein",
    "azerty",
}


class AuthService:
    pwd_context = CryptContext(schemes=["bcrypt", "pbkdf2_sha256"], deprecated="auto")
    ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES = settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    @staticmethod
    def _to_utc(value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    @staticmethod
    def _hash_token(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    @staticmethod
    def _generate_secure_token() -> str:
        return secrets.token_urlsafe(48)

    @classmethod
    def _build_reset_link(cls, token: str) -> str:
        base_url = settings.FRONTEND_RESET_PASSWORD_URL.rstrip("/")
        return f"{base_url}?token={token}"

    @classmethod
    def verify_password(cls, plain_password: str, hashed_password: str) -> bool:
        try:
            return cls.pwd_context.verify(plain_password, hashed_password)
        except UnknownHashError:
            logger.warning("Password verification skipped: stored hash format is invalid")
            return False

    @classmethod
    def get_password_hash(cls, password: str) -> str:
        return cls.pwd_context.hash(password)

    @classmethod
    def validate_password_strength(cls, password: str) -> None:
        policy_errors: list[str] = []

        if len(password) < settings.PASSWORD_MIN_LENGTH:
            policy_errors.append(
                f"Password must be at least {settings.PASSWORD_MIN_LENGTH} characters long"
            )

        if len(password) > settings.PASSWORD_MAX_LENGTH:
            policy_errors.append(
                f"Password must be at most {settings.PASSWORD_MAX_LENGTH} characters long"
            )

        if settings.PASSWORD_REQUIRE_UPPERCASE and not re.search(r"[A-Z]", password):
            policy_errors.append("Password must include at least one uppercase letter")

        if settings.PASSWORD_REQUIRE_LOWERCASE and not re.search(r"[a-z]", password):
            policy_errors.append("Password must include at least one lowercase letter")

        if settings.PASSWORD_REQUIRE_DIGIT and not re.search(r"\d", password):
            policy_errors.append("Password must include at least one digit")

        if settings.PASSWORD_REQUIRE_SPECIAL and not re.search(r"[^A-Za-z0-9]", password):
            policy_errors.append("Password must include at least one special character")

        if not settings.PASSWORD_ALLOW_SPACES and re.search(r"\s", password):
            policy_errors.append("Password must not contain spaces")

        if settings.PASSWORD_DISALLOW_COMMON and password.lower() in COMMON_WEAK_PASSWORDS:
            policy_errors.append("Password is too common")

        if policy_errors:
            logger.warning("Password policy validation failed")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"message": "Password policy validation failed", "errors": policy_errors},
            )

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User | None:
        logger.debug(f"DB query: get_user_by_email email={email}")
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_roles(db: Session, user_id: int) -> list[str]:
        logger.debug(f"DB query: get_user_roles user_id={user_id}")
        rows = (
            db.query(Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .filter(UserRole.user_id == user_id)
            .all()
        )
        return [row[0] for row in rows]

    @staticmethod
    def get_user_roles_bulk(db: Session, user_ids: list[int]) -> dict[int, list[str]]:
        if not user_ids:
            return {}
        rows = (
            db.query(UserRole.user_id, Role.name)
            .join(Role, UserRole.role_id == Role.id)
            .filter(UserRole.user_id.in_(user_ids))
            .all()
        )
        result: dict[int, list[str]] = {uid: [] for uid in user_ids}
        for user_id, role_name in rows:
            result.setdefault(user_id, []).append(role_name)
        return result

    @classmethod
    def authenticate_user(cls, db: Session, email: str, password: str) -> User | None:
        logger.info(f"Authentication attempt email={email}")
        user = cls.get_user_by_email(db, email)
        if not user or not user.status:
            logger.warning(f"Authentication failed: user not found or inactive email={email}")
            return None
        if not cls.verify_password(password, user.password_hash):
            logger.warning(f"Authentication failed: invalid password email={email}")
            return None
        logger.info(f"Authentication successful user_id={user.id} email={email}")
        return user

    @classmethod
    def create_access_token(cls, data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
        to_encode = data.copy()
        now = cls._now()
        expire = now + (
            expires_delta or timedelta(minutes=cls.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        to_encode.update(
            {
                "exp": expire,
                "iat": now,
                "nbf": now,
                "jti": str(uuid4()),
                "typ": data.get("typ", "access"),
            }
        )
        logger.debug(f"Creating access token for sub={data.get('sub')}")
        return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

    @classmethod
    def decode_access_token(cls, token: str) -> dict[str, Any]:
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
            return payload
        except InvalidTokenError as exc:
            logger.warning("JWT decode failed", exc_info=True)
            raise credentials_exception from exc

    @classmethod
    def create_user_session(
        cls,
        db: Session,
        user: User,
        ip_address: str | None = None,
        user_agent: str | None = None,
        device_name: str | None = None,
    ) -> tuple[UserSession, str]:
        refresh_token = cls._generate_secure_token()
        now = cls._now()
        session = UserSession(
            id=str(uuid4()),
            user_id=user.id,
            refresh_token_hash=cls._hash_token(refresh_token),
            refresh_token_expires_at=now + timedelta(days=cls.REFRESH_TOKEN_EXPIRE_DAYS),
            created_at=now,
            last_used_at=now,
            ip_address=ip_address,
            user_agent=user_agent,
            device_name=device_name,
            is_active=True,
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        logger.info(f"Auth session created session_id={session.id} user_id={user.id}")
        return session, refresh_token

    @classmethod
    def get_session_by_id(cls, db: Session, session_id: str) -> UserSession | None:
        return db.query(UserSession).filter(UserSession.id == session_id).first()

    @classmethod
    def get_active_session(cls, db: Session, session_id: str) -> UserSession | None:
        session = cls.get_session_by_id(db, session_id)
        if session is None:
            return None
        if not session.is_active or session.revoked_at is not None:
            return None
        return session

    @classmethod
    def build_token_response(
        cls,
        db: Session,
        user: User,
        session: UserSession,
        refresh_token: str,
    ) -> dict[str, Any]:
        roles = cls.get_user_roles(db, user.id)
        access_token = cls.create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email,
                "roles": roles,
                "sid": session.id,
                "typ": "access",
            }
        )
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": cls.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "refresh_expires_in": cls.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
            "session_id": session.id,
        }

    @classmethod
    def refresh_user_session(
        cls,
        db: Session,
        refresh_token: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> tuple[User, UserSession, str]:
        token_hash = cls._hash_token(refresh_token)
        now = cls._now()
        session = (
            db.query(UserSession)
            .filter(UserSession.refresh_token_hash == token_hash)
            .first()
        )
        if session is None or not session.is_active or session.revoked_at is not None:
            logger.warning("Refresh token rejected: session missing or revoked")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )
        if cls._to_utc(session.refresh_token_expires_at) < now:
            logger.warning(f"Refresh token expired session_id={session.id}")
            session.is_active = False
            session.revoked_at = now
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired",
            )

        user = db.query(User).filter(User.id == session.user_id).first()
        if user is None or not user.status:
            logger.warning(f"Refresh rejected for inactive or missing user session_id={session.id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not available",
            )

        new_refresh_token = cls._generate_secure_token()
        session.refresh_token_hash = cls._hash_token(new_refresh_token)
        session.refresh_token_expires_at = now + timedelta(days=cls.REFRESH_TOKEN_EXPIRE_DAYS)
        session.last_used_at = now
        session.ip_address = ip_address or session.ip_address
        session.user_agent = user_agent or session.user_agent
        db.commit()
        db.refresh(session)
        logger.info(f"Session refreshed session_id={session.id} user_id={user.id}")
        return user, session, new_refresh_token

    @classmethod
    def revoke_session(cls, db: Session, session_id: str, user_id: int | None = None) -> bool:
        session = cls.get_session_by_id(db, session_id)
        if session is None:
            return False
        if user_id is not None and session.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        if session.revoked_at is None:
            session.revoked_at = cls._now()
        session.is_active = False
        db.commit()
        logger.info(f"Session revoked session_id={session_id} user_id={session.user_id}")
        return True

    @classmethod
    def revoke_all_user_sessions(cls, db: Session, user_id: int, exclude_session_id: str | None = None) -> int:
        sessions = (
            db.query(UserSession)
            .filter(UserSession.user_id == user_id, UserSession.is_active.is_(True))
            .all()
        )
        revoked_count = 0
        now = cls._now()
        for session in sessions:
            if exclude_session_id is not None and session.id == exclude_session_id:
                continue
            session.is_active = False
            session.revoked_at = now
            revoked_count += 1
        db.commit()
        logger.info(f"All sessions revoked user_id={user_id} count={revoked_count}")
        return revoked_count

    @classmethod
    def request_password_reset(
        cls,
        db: Session,
        email: str,
        ip_address: str | None = None,
    ) -> None:
        user = cls.get_user_by_email(db, email)
        if user is None:
            logger.info(f"Password reset requested for unknown email={email}")
            return

        token = cls._generate_secure_token()
        now = cls._now()
        reset_token = PasswordResetToken(
            id=str(uuid4()),
            user_id=user.id,
            token_hash=cls._hash_token(token),
            expires_at=now + timedelta(minutes=cls.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES),
            created_at=now,
            ip_address=ip_address,
        )
        db.add(reset_token)
        db.commit()
        logger.info(f"Password reset token created user_id={user.id}")
        cls.send_password_reset_email(user.email, cls._build_reset_link(token))

    @classmethod
    def send_password_reset_email(cls, email: str, reset_link: str) -> None:
        if not settings.SMTP_HOST or not settings.SMTP_FROM_EMAIL:
            logger.warning(
                f"SMTP not configured; password reset email skipped for email={email}"
            )
            return

        message = EmailMessage()
        message["Subject"] = "Password reset"
        message["From"] = settings.SMTP_FROM_EMAIL
        message["To"] = email
        message.set_content(
            "A password reset was requested for your account. "
            f"Use this link to continue: {reset_link}"
        )

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as smtp:
            if settings.SMTP_USE_TLS:
                smtp.starttls()
            if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            smtp.send_message(message)
        logger.info(f"Password reset email sent email={email}")

    @classmethod
    def reset_password(cls, db: Session, token: str, new_password: str) -> None:
        now = cls._now()
        token_hash = cls._hash_token(token)
        reset_token = (
            db.query(PasswordResetToken)
            .filter(PasswordResetToken.token_hash == token_hash)
            .first()
        )
        if reset_token is None or reset_token.used_at is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset token")
        if cls._to_utc(reset_token.expires_at) < now:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reset token expired")

        user = db.query(User).filter(User.id == reset_token.user_id).first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        cls.validate_password_strength(new_password)
        user.password_hash = cls.get_password_hash(new_password)
        reset_token.used_at = now
        db.commit()
        cls.revoke_all_user_sessions(db, user.id)
        logger.info(f"Password reset completed user_id={user.id}")

    @classmethod
    def change_password(
        cls,
        db: Session,
        user: User,
        current_password: str,
        new_password: str,
    ) -> None:
        if not cls.verify_password(current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect",
            )

        if cls.verify_password(new_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be different from the current password",
            )

        cls.validate_password_strength(new_password)
        user.password_hash = cls.get_password_hash(new_password)
        db.commit()
        cls.revoke_all_user_sessions(db, user.id)
        logger.info(f"Password changed user_id={user.id}")

    @classmethod
    def create_user(cls, db: Session, data) -> User:
        """Create a new user account with optional role assignments (admin only)."""
        if cls.get_user_by_email(db, data.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered",
            )
        cls.validate_password_strength(data.password)
        new_user = User(
            nom_fr=data.nom_fr,
            prenom_fr=data.prenom_fr,
            nom_ar=getattr(data, "nom_ar", None),
            prenom_ar=getattr(data, "prenom_ar", None),
            email=data.email,
            password_hash=cls.get_password_hash(data.password),
            tel=getattr(data, "tel", None),
            status=True,
        )
        db.add(new_user)
        db.flush()  # populate new_user.id before role inserts
        for role_name in (data.roles or []):
            role = db.query(Role).filter(Role.name.ilike(role_name)).first()
            if role is None:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Role '{role_name}' does not exist",
                )
            db.add(UserRole(user_id=new_user.id, role_id=role.id))
        db.commit()
        db.refresh(new_user)
        logger.info(f"User created user_id={new_user.id} email={new_user.email}")
        return new_user

    @classmethod
    def list_users(cls, db: Session, skip: int = 0, limit: int = 100) -> list[User]:
        skip = max(skip, 0)
        limit = min(max(limit, 1), 500)
        return db.query(User).order_by(User.id).offset(skip).limit(limit).all()

    @classmethod
    def update_profile(cls, db: Session, current_user: User, data) -> User:
        update_data = data.model_dump(exclude_unset=True)
        if "email" in update_data:
            existing = cls.get_user_by_email(db, update_data["email"])
            if existing and existing.id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email is already registered",
                )
        for field, value in update_data.items():
            setattr(current_user, field, value)
        db.commit()
        db.refresh(current_user)
        logger.info(f"Profile updated user_id={current_user.id}")
        return current_user

    @classmethod
    def update_user_admin(cls, db: Session, user_id: int, data) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        update_data = data.model_dump(exclude_unset=True)

        if "email" in update_data:
            existing = cls.get_user_by_email(db, update_data["email"])
            if existing and existing.id != user.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email is already registered",
                )

        if "password" in update_data and update_data["password"]:
            cls.validate_password_strength(update_data["password"])
            user.password_hash = cls.get_password_hash(update_data["password"])
        update_data.pop("password", None)

        roles = update_data.pop("roles", None)

        for field, value in update_data.items():
            setattr(user, field, value)

        if roles is not None:
            # Capture old roles for audit logging before deletion
            old_roles = [
                row[0]
                for row in db.query(Role.name)
                .join(UserRole, UserRole.role_id == Role.id)
                .filter(UserRole.user_id == user.id)
                .all()
            ]

            db.query(UserRole).filter(UserRole.user_id == user.id).delete()
            for role_name in roles:
                role = db.query(Role).filter(Role.name.ilike(role_name)).first()
                if role is None:
                    db.rollback()
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Role '{role_name}' does not exist",
                    )
                db.add(UserRole(user_id=user.id, role_id=role.id))

            new_roles = sorted(r.lower() for r in roles)
            old_roles_sorted = sorted(r.lower() for r in old_roles)
            if old_roles_sorted != new_roles:
                logger.info(
                    "role_change user_id=%s old_roles=%s new_roles=%s",
                    user.id,
                    old_roles_sorted,
                    new_roles,
                )
                # Invalidate all active sessions so stale role claims cannot be used.
                cls.revoke_all_user_sessions(db, user.id)
                logger.info("sessions_revoked_after_role_change user_id=%s", user.id)

        db.commit()
        db.refresh(user)
        logger.info(f"Admin updated user user_id={user.id}")
        return user

    @classmethod
    def delete_user_admin(cls, db: Session, user_id: int, current_admin_id: int) -> None:
        if user_id == current_admin_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot delete current user")
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        db.query(UserRole).filter(UserRole.user_id == user.id).delete()
        db.query(UserSession).filter(UserSession.user_id == user.id).delete()
        db.delete(user)
        db.commit()
        logger.info(f"Admin deleted user user_id={user_id}")
