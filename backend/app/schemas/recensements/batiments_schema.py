from pydantic import BaseModel
from typing import Optional
from decimal import Decimal

class BatimentBase(BaseModel):
    recensement_id: int
    type_batiment_id: int
    nombre: Optional[int] = None
    surface: Optional[Decimal] = None

class BatimentCreate(BatimentBase):
    pass

class BatimentUpdate(BaseModel):
    nombre: Optional[int] = None
    surface: Optional[Decimal] = None

class Batiment(BatimentBase):
    class Config:
        from_attributes = True

class MaterielBase(BaseModel):
    recensement_id: int
    type_materiel_id: int
    nombre: Optional[int] = None

class MaterielCreate(MaterielBase):
    pass

class MaterielUpdate(BaseModel):
    nombre: Optional[int] = None

class Materiel(MaterielBase):
    class Config:
        from_attributes = True

class MainOeuvreBase(BaseModel):
    recensement_id: int
    type_travail_id: int
    sexe_id: int
    type_temps_id: int
    nb: Optional[int] = None

class MainOeuvreCreate(MainOeuvreBase):
    pass

class MainOeuvreUpdate(BaseModel):
    nb: Optional[int] = None

class MainOeuvre(MainOeuvreBase):
    class Config:
        from_attributes = True

class MenageAgricoleBase(BaseModel):
    recensement_id: int
    nb_personnes: Optional[int] = None
    nb_adultes: Optional[int] = None
    nb_enfants: Optional[int] = None

class MenageAgricoleCreate(MenageAgricoleBase):
    pass

class MenageAgricoleUpdate(BaseModel):
    nb_personnes: Optional[int] = None
    nb_adultes: Optional[int] = None
    nb_enfants: Optional[int] = None

class MenageAgricole(MenageAgricoleBase):
    class Config:
        from_attributes = True