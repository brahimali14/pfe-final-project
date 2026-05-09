from pydantic import BaseModel
from typing import Optional


class TypeRucheBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeRucheCreate(TypeRucheBase):
    pass


class TypeRucheUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeRuche(TypeRucheBase):
    id: int

    class Config:
        from_attributes = True
