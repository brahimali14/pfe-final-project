from pydantic import BaseModel
from typing import Optional


class ModeIrrigationBase(BaseModel):
    nom_fr: str
    nom_ar: str


class ModeIrrigationCreate(ModeIrrigationBase):
    pass


class ModeIrrigationUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class ModeIrrigation(ModeIrrigationBase):
    id: int

    class Config:
        from_attributes = True
