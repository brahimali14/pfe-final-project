from pydantic import BaseModel
from typing import Optional


class TypeMaterielBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeMaterielCreate(TypeMaterielBase):
    pass


class TypeMaterielUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeMateriel(TypeMaterielBase):
    id: int

    class Config:
        from_attributes = True
