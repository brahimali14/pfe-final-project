from pydantic import BaseModel, Field
from typing import Optional


MAX_COUNT = 100_000_000

class CheptelBase(BaseModel):
    recensement_id: int
    animal_type_id: int
    nombre_total: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)
    nb_femelle: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class CheptelCreate(CheptelBase):
    pass

class CheptelUpdate(BaseModel):
    nombre_total: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)
    nb_femelle: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class Cheptel(CheptelBase):
    class Config:
        from_attributes = True

class BovinBase(BaseModel):
    recensement_id: int
    categorie_bovin_id: int
    nombre: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class BovinCreate(BovinBase):
    pass

class BovinUpdate(BaseModel):
    nombre: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class Bovin(BovinBase):
    class Config:
        from_attributes = True

class AvicultureBase(BaseModel):
    recensement_id: int
    type_aviculture_id: int
    nb_ponte: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)
    nb_chaire: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class AvicultureCreate(AvicultureBase):
    pass

class AvicultureUpdate(BaseModel):
    nb_ponte: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)
    nb_chaire: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class Aviculture(AvicultureBase):
    class Config:
        from_attributes = True

class ApicultureBase(BaseModel):
    recensement_id: int
    type_ruche_id: int
    nb_ruches_total: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)
    nb_ruches_pleine: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class ApicultureCreate(ApicultureBase):
    pass

class ApicultureUpdate(BaseModel):
    nb_ruches_total: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)
    nb_ruches_pleine: Optional[int] = Field(default=None, ge=0, le=MAX_COUNT)

class Apiculture(ApicultureBase):
    class Config:
        from_attributes = True