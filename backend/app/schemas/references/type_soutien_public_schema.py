from pydantic import BaseModel
from typing import Optional

class TypeSoutienPublicBase(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None

class TypeSoutienPublicCreate(TypeSoutienPublicBase):
    pass

class TypeSoutienPublicUpdate(TypeSoutienPublicBase):
    pass

class TypeSoutienPublic(TypeSoutienPublicBase):
    id: int

    class Config:
        from_attributes = True