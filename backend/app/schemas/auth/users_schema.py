from pydantic import BaseModel
from datetime import datetime

class UserBase(BaseModel):
    nom_fr: str
    nom_ar: str | None
    prenom_fr: str
    prenom_ar: str | None
    email: str
    password_hash: str
    tel: str | None
    status: bool | None

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    nom_fr: str | None
    nom_ar: str | None
    prenom_fr: str | None
    prenom_ar: str | None
    email: str | None
    password_hash: str | None
    tel: str | None
    status: bool | None

class User(UserBase):
    id: int
    created_at: datetime | None

    class Config:
        from_attributes = True