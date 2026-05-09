import logging
from collections.abc import Callable

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.config import settings
from app.models.auth.users import User
from app.services.auth_service import AuthService

logger = logging.getLogger(__name__)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def _extract_bearer_token_from_header(request: Request) -> str | None:
    auth_header = request.headers.get("authorization")
    if not auth_header:
        return None

    parts = auth_header.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    token = parts[1].strip()
    return token or None


def get_current_token_payload(
    request: Request,
    token: str | None = Depends(oauth2_scheme),
) -> dict:
    effective_token = token or _extract_bearer_token_from_header(request)
    if not effective_token:
        effective_token = request.cookies.get(settings.ACCESS_TOKEN_COOKIE_NAME)

    if not effective_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = AuthService.decode_access_token(effective_token)
    token_type = payload.get("typ")
    if token_type != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


def get_current_user(
    payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
) -> User:
    user_id_raw = payload.get("sub")
    session_id = payload.get("sid")

    if user_id_raw is None or session_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = int(user_id_raw)
    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.status:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )

    session = AuthService.get_active_session(db, session_id)
    if session is None or session.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session is no longer active",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Territory guard: AGENT without an assigned territory cannot proceed.
    # Deferred import to avoid circular dependency at module load time.
    from app.core.territory import get_territory_scope  # noqa: PLC0415

    scope = get_territory_scope(db, user)
    if scope is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "NO_TERRITORY_ASSIGNED",
                "message": (
                    "Votre compte n'a pas de territoire assigné. "
                    "Veuillez contacter un administrateur."
                ),
            },
        )

    return user


def require_roles(*allowed_roles: str) -> Callable:
    allowed = {role.lower() for role in allowed_roles}

    def role_checker(
        request: Request,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> User:
        user_roles = {role.lower() for role in AuthService.get_user_roles(db, current_user.id)}
        if allowed and not user_roles.intersection(allowed):
            logger.warning(
                "access_denied user_id=%s endpoint=%s method=%s "
                "required_roles=%s user_roles=%s",
                current_user.id,
                request.url.path,
                request.method,
                sorted(allowed),
                sorted(user_roles),
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return role_checker
