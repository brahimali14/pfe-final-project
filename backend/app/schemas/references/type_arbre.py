from pydantic import BaseModel
from typing import Optional


class TypeArbreBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeArbreCreate(TypeArbreBase):
    pass


class TypeArbreUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeArbre(TypeArbreBase):
    id: int

    class Config:
        from_attributes = True
