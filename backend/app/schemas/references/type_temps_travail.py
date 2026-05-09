from pydantic import BaseModel
from typing import Optional


class TypeTempsTravailBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeTempsTravailCreate(TypeTempsTravailBase):
    pass


class TypeTempsTravailUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeTempsTravail(TypeTempsTravailBase):
    id: int

    class Config:
        from_attributes = True
