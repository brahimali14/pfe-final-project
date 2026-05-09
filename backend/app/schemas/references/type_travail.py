from pydantic import BaseModel
from typing import Optional


class TypeTravailBase(BaseModel):
    nom_fr: str
    nom_ar: str
    categorie: str


class TypeTravailCreate(TypeTravailBase):
    pass


class TypeTravailUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None
    categorie: Optional[str] = None


class TypeTravail(TypeTravailBase):
    id: int

    class Config:
        from_attributes = True
