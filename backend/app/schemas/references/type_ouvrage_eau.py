from pydantic import BaseModel
from typing import Optional


class TypeOuvrageEauBase(BaseModel):
    nom_fr: str
    nom_ar: str
    categorie: str


class TypeOuvrageEauCreate(TypeOuvrageEauBase):
    pass


class TypeOuvrageEauUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None
    categorie: Optional[str] = None


class TypeOuvrageEau(TypeOuvrageEauBase):
    id: int

    class Config:
        from_attributes = True
