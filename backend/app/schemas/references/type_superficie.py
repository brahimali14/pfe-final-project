from pydantic import BaseModel
from typing import Optional


class TypeSuperficieBase(BaseModel):
    nom_fr: str
    nom_ar: str
    categorie: str


class TypeSuperficieCreate(TypeSuperficieBase):
    pass


class TypeSuperficieUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None
    categorie: Optional[str] = None


class TypeSuperficie(TypeSuperficieBase):
    id: int

    class Config:
        from_attributes = True
