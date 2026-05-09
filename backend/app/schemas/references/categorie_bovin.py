from pydantic import BaseModel
from typing import Optional


class CategorieBovinBase(BaseModel):
    nom_fr: str
    nom_ar: str


class CategorieBovinCreate(CategorieBovinBase):
    pass


class CategorieBovinUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class CategorieBovin(CategorieBovinBase):
    id: int

    class Config:
        from_attributes = True
