from pydantic import BaseModel
from typing import Optional


class TypeAvicultureBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeAvicultureCreate(TypeAvicultureBase):
    pass


class TypeAvicultureUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeAviculture(TypeAvicultureBase):
    id: int

    class Config:
        from_attributes = True
