from pydantic import BaseModel
from typing import Optional


class CategorieCultureBase(BaseModel):
    nom_fr: str
    nom_ar: str


class CategorieCultureCreate(CategorieCultureBase):
    pass


class CategorieCultureUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class CategorieCulture(CategorieCultureBase):
    id: int

    class Config:
        from_attributes = True
