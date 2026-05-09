import logging

from fastapi import APIRouter, Body, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.config import settings
from app.core.rbac import RoleEnum
from app.dependencies.auth import get_current_token_payload, get_current_user, require_roles
from app.dependencies.rate_limit import (
    auth_change_password_limiter,
    auth_forgot_password_limiter,
    auth_login_limiter,
    auth_logout_limiter,
    auth_refresh_limiter,
    auth_reset_password_limiter,
)
from app.models.auth.users import User
from app.schemas.auth.auth_schema import (
    AdminUserUpdateRequest,
    ChangePasswordRequest,
    CurrentUserResponse,
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RefreshTokenRequest,
    RegisterRequest,
    UpdateProfileRequest,
    ResetPasswordRequest,
    TokenResponse,
)
from app.services.auth_service import AuthService
from app.services.login_attempt_service import LoginAttemptService
from app.models.references.wilaya import Wilaya
from app.models.references.commune import Commune
from app.models.territory.user_territory import UserTerritory
from app.schemas.territory import TerritoryWithNamesResponse

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)


def _set_auth_cookies(response: Response, token_response: dict) -> None:
    max_access_age = int(token_response.get("expires_in", settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60))
    max_refresh_age = int(token_response.get("refresh_expires_in", settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60))

    cookie_common = {
        "httponly": True,
        "secure": settings.cookie_secure,
        "samesite": settings.cookie_samesite,
        "path": settings.COOKIE_PATH,
    }
    if settings.COOKIE_DOMAIN:
        cookie_common["domain"] = settings.COOKIE_DOMAIN

    response.set_cookie(
        key=settings.ACCESS_TOKEN_COOKIE_NAME,
        value=token_response["access_token"],
        max_age=max_access_age,
        **cookie_common,
    )
    response.set_cookie(
        key=settings.REFRESH_TOKEN_COOKIE_NAME,
        value=token_response["refresh_token"],
        max_age=max_refresh_age,
        **cookie_common,
    )


def _clear_auth_cookies(response: Response) -> None:
    cookie_common = {
        "path": settings.COOKIE_PATH,
        "secure": settings.cookie_secure,
        "httponly": True,
        "samesite": settings.cookie_samesite,
    }
    if settings.COOKIE_DOMAIN:
        cookie_common["domain"] = settings.COOKIE_DOMAIN

    response.delete_cookie(settings.ACCESS_TOKEN_COOKIE_NAME, **cookie_common)
    response.delete_cookie(settings.REFRESH_TOKEN_COOKIE_NAME, **cookie_common)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    _=Depends(auth_login_limiter),
):
    logger.info(f"Login attempt email={payload.email}")
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = AuthService.authenticate_user(db, payload.email, payload.password)
    if not user:
        LoginAttemptService.log_login_attempt(
            db=db,
            email=payload.email,
            login_status="failed_password",
            ip_address=ip_address,
            user_agent=user_agent,
            attempt_reason="Email or password is incorrect",
        )
        logger.warning(f"Failed login attempt email={payload.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect",
        )

    roles = AuthService.get_user_roles(db, user.id)
    primary_role = roles[0] if roles else None
    LoginAttemptService.log_login_attempt(
        db=db,
        email=payload.email,
        login_status="success",
        user_id=user.id,
        role_name=primary_role,
        ip_address=ip_address,
        user_agent=user_agent,
        attempt_reason="Authentication successful",
    )

    session, refresh_token = AuthService.create_user_session(
        db,
        user,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    token_response = AuthService.build_token_response(db, user, session, refresh_token)
    _set_auth_cookies(response, token_response)
    logger.info(f"Login successful user_id={user.id} session_id={session.id}")
    return TokenResponse(**token_response)


@router.post("/refresh", response_model=TokenResponse)
def refresh_tokens(
    request: Request,
    response: Response,
    payload: RefreshTokenRequest | None = Body(default=None),
    db: Session = Depends(get_db),
    _=Depends(auth_refresh_limiter),
):
    logger.info("Refresh token request received")

    refresh_token = None
    if payload is not None:
        refresh_token = payload.refresh_token
    if not refresh_token:
        refresh_token = request.cookies.get(settings.REFRESH_TOKEN_COOKIE_NAME)

    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    user, session, refresh_token = AuthService.refresh_user_session(
        db,
        refresh_token,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    token_response = AuthService.build_token_response(db, user, session, refresh_token)
    _set_auth_cookies(response, token_response)
    return TokenResponse(**token_response)


@router.post("/logout", response_model=MessageResponse)
def logout(
    response: Response,
    current_user: User = Depends(get_current_user),
    token_payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
    _=Depends(auth_logout_limiter),
):
    session_id = token_payload.get("sid")
    if session_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")
    AuthService.revoke_session(db, session_id, current_user.id)
    _clear_auth_cookies(response)
    logger.info(f"Logout successful user_id={current_user.id} session_id={session_id}")
    return MessageResponse(message="Logout successful")


@router.post("/logout-all", response_model=MessageResponse)
def logout_all(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _=Depends(auth_logout_limiter),
):
    revoked_count = AuthService.revoke_all_user_sessions(db, current_user.id)
    _clear_auth_cookies(response)
    logger.info(f"Logout all sessions user_id={current_user.id} count={revoked_count}")
    return MessageResponse(message="All sessions revoked")


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
    _=Depends(auth_forgot_password_limiter),
):
    logger.info(f"Forgot password request email={payload.email}")
    AuthService.request_password_reset(
        db,
        payload.email,
        ip_address=request.client.host if request.client else None,
    )
    return MessageResponse(message="If the account exists, a reset email has been sent")


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(
    payload: ResetPasswordRequest,
    db: Session = Depends(get_db),
    _=Depends(auth_reset_password_limiter),
):
    logger.info("Password reset submission received")
    AuthService.reset_password(db, payload.token, payload.new_password)
    return MessageResponse(message="Password reset successful")


@router.post("/change-password", response_model=MessageResponse)
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _=Depends(auth_change_password_limiter),
):
    logger.info(f"Change password request user_id={current_user.id}")
    AuthService.change_password(db, current_user, payload.current_password, payload.new_password)
    return MessageResponse(message="Password changed successfully. Please sign in again")


@router.get("/me", response_model=CurrentUserResponse)
def read_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    logger.info(f"GET /me user_id={current_user.id}")
    roles = AuthService.get_user_roles(db, current_user.id)
    return CurrentUserResponse(
        id=current_user.id,
        nom_fr=current_user.nom_fr,
        prenom_fr=current_user.prenom_fr,
        nom_ar=current_user.nom_ar,
        prenom_ar=current_user.prenom_ar,
        email=current_user.email,
        tel=current_user.tel,
        status=bool(current_user.status),
        roles=roles,
        created_at=current_user.created_at,
    )


@router.get("/me/territories", response_model=list[TerritoryWithNamesResponse])
def read_my_territories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return territory assignments for the currently authenticated user, enriched with names."""
    logger.info(f"GET /me/territories user_id={current_user.id}")
    territories = (
        db.query(UserTerritory)
        .filter(UserTerritory.user_id == current_user.id)
        .all()
    )
    result = []
    for t in territories:
        wilaya_nom_fr = wilaya_nom_ar = commune_nom_fr = commune_nom_ar = None
        if t.wilaya_id:
            wilaya = db.query(Wilaya).filter(Wilaya.id == t.wilaya_id).first()
            if wilaya:
                wilaya_nom_fr = wilaya.nom_fr
                wilaya_nom_ar = wilaya.nom_ar
        if t.commune_id:
            commune = db.query(Commune).filter(Commune.id == t.commune_id).first()
            if commune:
                commune_nom_fr = commune.nom_fr
                commune_nom_ar = commune.nom_ar
                # also resolve wilaya via commune if not directly set
                if not wilaya_nom_fr and commune.wilaya_id:
                    wilaya = db.query(Wilaya).filter(Wilaya.id == commune.wilaya_id).first()
                    if wilaya:
                        wilaya_nom_fr = wilaya.nom_fr
                        wilaya_nom_ar = wilaya.nom_ar
        result.append(TerritoryWithNamesResponse(
            id=t.id,
            user_id=t.user_id,
            scope_type=t.scope_type,
            wilaya_id=t.wilaya_id,
            wilaya_nom_fr=wilaya_nom_fr,
            wilaya_nom_ar=wilaya_nom_ar,
            commune_id=t.commune_id,
            commune_nom_fr=commune_nom_fr,
            commune_nom_ar=commune_nom_ar,
        ))
    return result


@router.put("/profile", response_model=CurrentUserResponse)
def update_profile(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(f"PUT /profile user_id={current_user.id}")
    updated = AuthService.update_profile(db, current_user, payload)
    roles = AuthService.get_user_roles(db, updated.id)
    return CurrentUserResponse(
        id=updated.id,
        nom_fr=updated.nom_fr,
        prenom_fr=updated.prenom_fr,
        nom_ar=updated.nom_ar,
        prenom_ar=updated.prenom_ar,
        email=updated.email,
        tel=updated.tel,
        status=bool(updated.status),
        roles=roles,
        created_at=updated.created_at,
    )


@router.post("/register", response_model=CurrentUserResponse, status_code=201)
def register_user(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    """Create a new user account. Admin only."""
    logger.info(f"POST /register email={payload.email}")
    new_user = AuthService.create_user(db, payload)
    roles = AuthService.get_user_roles(db, new_user.id)
    return CurrentUserResponse(
        id=new_user.id,
        nom_fr=new_user.nom_fr,
        prenom_fr=new_user.prenom_fr,
        nom_ar=new_user.nom_ar,
        prenom_ar=new_user.prenom_ar,
        email=new_user.email,
        tel=new_user.tel,
        status=bool(new_user.status),
        roles=roles,
        created_at=new_user.created_at,
    )


@router.get("/users", response_model=list[CurrentUserResponse])
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    logger.info(f"GET /users skip={skip} limit={limit}")
    users = AuthService.list_users(db, skip=skip, limit=limit)
    roles_by_user = AuthService.get_user_roles_bulk(db, [user.id for user in users])
    result: list[CurrentUserResponse] = []
    for user in users:
        roles = roles_by_user.get(user.id, [])
        result.append(
            CurrentUserResponse(
                id=user.id,
                nom_fr=user.nom_fr,
                prenom_fr=user.prenom_fr,
                nom_ar=user.nom_ar,
                prenom_ar=user.prenom_ar,
                email=user.email,
                tel=user.tel,
                status=bool(user.status),
                roles=roles,
                created_at=user.created_at,
            )
        )
    return result


@router.put("/users/{user_id}", response_model=CurrentUserResponse)
def update_user_admin(
    user_id: int,
    payload: AdminUserUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    logger.info(f"PUT /users/{user_id}")
    updated = AuthService.update_user_admin(db, user_id, payload)
    roles = AuthService.get_user_roles(db, updated.id)
    return CurrentUserResponse(
        id=updated.id,
        nom_fr=updated.nom_fr,
        prenom_fr=updated.prenom_fr,
        nom_ar=updated.nom_ar,
        prenom_ar=updated.prenom_ar,
        email=updated.email,
        tel=updated.tel,
        status=bool(updated.status),
        roles=roles,
        created_at=updated.created_at,
    )


@router.delete("/users/{user_id}", response_model=MessageResponse)
def delete_user_admin(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    logger.info(f"DELETE /users/{user_id}")
    AuthService.delete_user_admin(db, user_id=user_id, current_admin_id=current_user.id)
    return MessageResponse(message="User deleted successfully")
