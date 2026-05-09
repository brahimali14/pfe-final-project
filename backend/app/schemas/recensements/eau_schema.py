from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal


MAX_AREA = Decimal("999999999.99")
MAX_COUNT = 100_000_000

class OuvrageEauBase(BaseModel):
    recensement_id: int
    type_ouvrage_id: int
    nombre: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class OuvrageEauCreate(OuvrageEauBase):
    pass

class OuvrageEauUpdate(BaseModel):
    nombre: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class OuvrageEau(OuvrageEauBase):
    class Config:
        from_attributes = True

class IrrigationBase(BaseModel):
    recensement_id: int
    mode_irrigation_id: int
    surface: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)

class IrrigationCreate(IrrigationBase):
    pass

class IrrigationUpdate(BaseModel):
    surface: Optional[Decimal] = Field(default=None, ge=Decimal("0"), le=MAX_AREA)

class Irrigation(IrrigationBase):
    class Config:
        from_attributes = True

class IntrantBase(BaseModel):
    recensement_id: int
    semences_selectionnees: Optional[bool] = None
    semences_certifiees: Optional[bool] = None
    bio: Optional[bool] = None
    semences_ferme: Optional[bool] = None
    engrais_azotes: Optional[bool] = None
    engrais_phosphates: Optional[bool] = None
    engrais_mineraux: Optional[bool] = None
    fumier_organique: Optional[bool] = None
    produits_phytosanitaires: Optional[bool] = None

class IntrantCreate(IntrantBase):
    pass

class IntrantUpdate(IntrantBase):
    pass

class Intrant(IntrantBase):
    class Config:
        from_attributes = True