from pydantic import BaseModel
from typing import Optional

class TypeMarcheBase(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None

class TypeMarcheCreate(TypeMarcheBase):
    pass

class TypeMarcheUpdate(TypeMarcheBase):
    pass

class TypeMarche(TypeMarcheBase):
    id: int

    class Config:
        from_attributes = True