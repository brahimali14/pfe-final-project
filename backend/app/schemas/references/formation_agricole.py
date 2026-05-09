from pydantic import BaseModel
from typing import Optional


class FormationAgricoleBase(BaseModel):
    nom_fr: str
    nom_ar: str


class FormationAgricoleCreate(FormationAgricoleBase):
    pass


class FormationAgricoleUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class FormationAgricole(FormationAgricoleBase):
    id: int

    class Config:
        from_attributes = True
