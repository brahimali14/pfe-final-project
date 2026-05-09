from pydantic import BaseModel
from typing import Optional


class TypeBatimentBase(BaseModel):
    nom_fr: str
    nom_ar: str
    categorie_id: int


class TypeBatimentCreate(TypeBatimentBase):
    pass


class TypeBatimentUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None
    categorie_id: Optional[int] = None


class TypeBatiment(TypeBatimentBase):
    id: int

    class Config:
        from_attributes = True
