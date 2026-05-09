from pydantic import BaseModel
from typing import Optional


class StatutJuridiqueBase(BaseModel):
    nom_fr: str
    nom_ar: str


class StatutJuridiqueCreate(StatutJuridiqueBase):
    pass


class StatutJuridiqueUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class StatutJuridique(StatutJuridiqueBase):
    id: int

    class Config:
        from_attributes = True
