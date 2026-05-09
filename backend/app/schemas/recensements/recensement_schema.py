from pydantic import BaseModel
from typing import Optional
from datetime import date

class RecensementBase(BaseModel):
    campagne_id: int
    exploitation_id: int
    recenseur_id: Optional[int] = None
    controleur_id: Optional[int] = None
    date_recensement: Optional[date] = None
    date_controle: Optional[date] = None
    status_id: Optional[int] = None

class RecensementCreate(RecensementBase):
    pass

class RecensementUpdate(BaseModel):
    campagne_id: Optional[int] = None
    exploitation_id: Optional[int] = None
    recenseur_id: Optional[int] = None
    controleur_id: Optional[int] = None
    date_recensement: Optional[date] = None
    date_controle: Optional[date] = None
    status_id: Optional[int] = None

class Recensement(RecensementBase):
    id: int

    class Config:
        from_attributes = True