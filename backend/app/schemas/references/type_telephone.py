from pydantic import BaseModel
from typing import Optional


class TypeTelephoneBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeTelephoneCreate(TypeTelephoneBase):
    pass


class TypeTelephoneUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeTelephone(TypeTelephoneBase):
    id: int

    class Config:
        from_attributes = True
