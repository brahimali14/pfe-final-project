from pydantic import BaseModel
from typing import Optional


class TypeAnimalBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeAnimalCreate(TypeAnimalBase):
    pass


class TypeAnimalUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeAnimal(TypeAnimalBase):
    id: int

    class Config:
        from_attributes = True
