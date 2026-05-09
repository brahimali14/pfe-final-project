from pydantic import BaseModel
from typing import Optional


class NiveauInstructionBase(BaseModel):
    nom_fr: str
    nom_ar: str


class NiveauInstructionCreate(NiveauInstructionBase):
    pass


class NiveauInstructionUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class NiveauInstruction(NiveauInstructionBase):
    id: int

    class Config:
        from_attributes = True
