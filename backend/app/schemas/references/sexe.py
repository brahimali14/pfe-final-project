from pydantic import BaseModel
from typing import Optional


class SexeBase(BaseModel):
    nom_fr: str
    nom_ar: str


class SexeCreate(SexeBase):
    pass


class SexeUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class Sexe(SexeBase):
    id: int

    class Config:
        from_attributes = True
