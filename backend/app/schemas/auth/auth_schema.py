from datetime import datetime

from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_expires_in: int
    session_id: str


class TokenPayload(BaseModel):
    sub: int
    email: EmailStr
    roles: list[str] = []
    sid: str | None = None
    typ: str | None = None
    jti: str | None = None
    exp: int | None = None


class CurrentUserResponse(BaseModel):
    id: int
    nom_fr: str
    prenom_fr: str
    nom_ar: str | None = None
    prenom_ar: str | None = None
    email: EmailStr
    tel: str | None = None
    status: bool
    roles: list[str]
    created_at: datetime | None

    class Config:
        from_attributes = True


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class MessageResponse(BaseModel):
    message: str


class RegisterRequest(BaseModel):
    nom_fr: str
    prenom_fr: str
    email: EmailStr
    password: str
    roles: list[str] = []
    nom_ar: str | None = None
    prenom_ar: str | None = None
    tel: str | None = None


class UpdateProfileRequest(BaseModel):
    nom_fr: str | None = None
    prenom_fr: str | None = None
    nom_ar: str | None = None
    prenom_ar: str | None = None
    email: EmailStr | None = None
    tel: str | None = None


class AdminUserUpdateRequest(BaseModel):
    nom_fr: str | None = None
    prenom_fr: str | None = None
    nom_ar: str | None = None
    prenom_ar: str | None = None
    email: EmailStr | None = None
    tel: str | None = None
    status: bool | None = None
    password: str | None = None
    roles: list[str] | None = None
