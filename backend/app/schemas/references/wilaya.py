from pydantic import BaseModel
from typing import Optional


class WilayaBase(BaseModel):
    code: str
    nom_fr: str
    nom_ar: Optional[str] = None
    geom: Optional[str] = None


class WilayaCreate(WilayaBase):
    pass


class WilayaUpdate(BaseModel):
    code: Optional[str] = None
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None
    geom: Optional[str] = None


class Wilaya(WilayaBase):
    id: int

    class Config:
        from_attributes = True