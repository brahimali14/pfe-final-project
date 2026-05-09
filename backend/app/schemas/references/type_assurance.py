from pydantic import BaseModel
from typing import Optional


class TypeAssuranceBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeAssuranceCreate(TypeAssuranceBase):
    pass


class TypeAssuranceUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeAssurance(TypeAssuranceBase):
    id: int

    class Config:
        from_attributes = True
