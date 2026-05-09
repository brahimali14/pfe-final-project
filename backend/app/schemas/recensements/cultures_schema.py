from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal


MAX_AREA = Decimal("999999999.99")
MAX_COUNT = 100_000_000

class CultureBase(BaseModel):
    recensement_id: int
    type_culture_id: int
    surface_sec: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)
    surface_irrigue: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)
    surface_intercalaire: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)

class CultureCreate(CultureBase):
    pass

class CultureUpdate(BaseModel):
    surface_sec: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)
    surface_irrigue: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)
    surface_intercalaire: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)

class Culture(CultureBase):
    class Config:
        from_attributes = True

class ArbreBase(BaseModel):
    recensement_id: int
    type_arbre_id: int
    nombre: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class ArbreCreate(ArbreBase):
    pass

class ArbreUpdate(BaseModel):
    nombre: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class Arbre(ArbreBase):
    class Config:
        from_attributes = True