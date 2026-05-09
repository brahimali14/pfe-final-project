from pydantic import BaseModel
from typing import Optional


class StatutTerreBase(BaseModel):
    nom_fr: str
    nom_ar: str


class StatutTerreCreate(StatutTerreBase):
    pass


class StatutTerreUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class StatutTerre(StatutTerreBase):
    id: int

    class Config:
        from_attributes = True
