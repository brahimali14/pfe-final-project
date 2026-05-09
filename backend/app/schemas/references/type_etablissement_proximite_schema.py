from pydantic import BaseModel
from typing import Optional

class TypeEtablissementProximiteBase(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None

class TypeEtablissementProximiteCreate(TypeEtablissementProximiteBase):
    pass

class TypeEtablissementProximiteUpdate(TypeEtablissementProximiteBase):
    pass

class TypeEtablissementProximite(TypeEtablissementProximiteBase):
    id: int

    class Config:
        from_attributes = True