from pydantic import BaseModel
from typing import Optional


class RecensementStatusBase(BaseModel):
    nom_fr: str
    nom_ar: str


class RecensementStatusCreate(RecensementStatusBase):
    pass


class RecensementStatusUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class RecensementStatus(RecensementStatusBase):
    id: int

    class Config:
        from_attributes = True
