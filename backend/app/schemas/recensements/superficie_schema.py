from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal


MAX_AREA = Decimal("999999999.99")

class SuperficieBase(BaseModel):
    recensement_id: int
    type_superficie_id: int
    surface_sec: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)
    surface_irrigue: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)

class SuperficieCreate(SuperficieBase):
    pass

class SuperficieUpdate(BaseModel):
    surface_sec: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)
    surface_irrigue: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)

class Superficie(SuperficieBase):
    class Config:
        from_attributes = True