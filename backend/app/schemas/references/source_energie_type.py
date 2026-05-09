from pydantic import BaseModel
from typing import Optional


class SourceEnergieTypeBase(BaseModel):
    nom_fr: str
    nom_ar: str


class SourceEnergieTypeCreate(SourceEnergieTypeBase):
    pass


class SourceEnergieTypeUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class SourceEnergieType(SourceEnergieTypeBase):
    id: int

    class Config:
        from_attributes = True
