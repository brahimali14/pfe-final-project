from pydantic import BaseModel
from typing import Optional

class TypeEcoulementBase(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None

class TypeEcoulementCreate(TypeEcoulementBase):
    pass

class TypeEcoulementUpdate(TypeEcoulementBase):
    pass

class TypeEcoulement(TypeEcoulementBase):
    id: int

    class Config:
        from_attributes = True