from pydantic import BaseModel
from typing import Optional


class TypeAccessibiliteBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeAccessibiliteCreate(TypeAccessibiliteBase):
    pass


class TypeAccessibiliteUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeAccessibilite(TypeAccessibiliteBase):
    id: int

    class Config:
        from_attributes = True
