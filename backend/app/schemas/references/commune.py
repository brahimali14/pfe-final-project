from pydantic import BaseModel
from typing import Optional

from .wilaya import Wilaya


class CommuneBase(BaseModel):
    wilaya_id: int
    nom_fr: str
    nom_ar: Optional[str] = None
    geom: Optional[str] = None


class CommuneCreate(CommuneBase):
    pass


class CommuneUpdate(BaseModel):
    wilaya_id: Optional[int] = None
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None
    geom: Optional[str] = None


class Commune(CommuneBase):
    id: int
    wilaya: Optional[Wilaya] = None

    class Config:
        from_attributes = True