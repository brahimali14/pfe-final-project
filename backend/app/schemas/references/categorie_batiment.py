from pydantic import BaseModel
from typing import Optional


class CategorieBatimentBase(BaseModel):
    nom_fr: str
    nom_ar: str


class CategorieBatimentCreate(CategorieBatimentBase):
    pass


class CategorieBatimentUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class CategorieBatiment(CategorieBatimentBase):
    id: int

    class Config:
        from_attributes = True
