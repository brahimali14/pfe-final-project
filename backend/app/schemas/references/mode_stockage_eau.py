from pydantic import BaseModel
from typing import Optional


class ModeStockageEauBase(BaseModel):
    nom_fr: str
    nom_ar: str


class ModeStockageEauCreate(ModeStockageEauBase):
    pass


class ModeStockageEauUpdate(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None


class ModeStockageEau(ModeStockageEauBase):
    id: int

    class Config:
        from_attributes = True
