from pydantic import BaseModel
from typing import Optional


class TypeCultureBase(BaseModel):
    categorie_id: int
    nom_fr: str
    nom_ar: str


class TypeCultureCreate(TypeCultureBase):
    pass


class TypeCultureUpdate(BaseModel):
    categorie_id: Optional[int] = None
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeCulture(TypeCultureBase):
    id: int

    class Config:
        from_attributes = True
