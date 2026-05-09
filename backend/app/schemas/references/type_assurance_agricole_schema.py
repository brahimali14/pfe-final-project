from pydantic import BaseModel
from typing import Optional

class TypeAssuranceAgricoleBase(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None

class TypeAssuranceAgricoleCreate(TypeAssuranceAgricoleBase):
    pass

class TypeAssuranceAgricoleUpdate(TypeAssuranceAgricoleBase):
    pass

class TypeAssuranceAgricole(TypeAssuranceAgricoleBase):
    id: int

    class Config:
        from_attributes = True