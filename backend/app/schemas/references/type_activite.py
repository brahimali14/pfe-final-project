from pydantic import BaseModel
from typing import Optional


class TypeActiviteBase(BaseModel):
    nom_fr: str
    nom_ar: str


class TypeActiviteCreate(TypeActiviteBase):
    pass


class TypeActiviteUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class TypeActivite(TypeActiviteBase):
    id: int

    class Config:
        from_attributes = True
