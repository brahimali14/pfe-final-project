from pydantic import BaseModel
from typing import Optional

class TypeOrganisationAgricoleBase(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None

class TypeOrganisationAgricoleCreate(TypeOrganisationAgricoleBase):
    pass

class TypeOrganisationAgricoleUpdate(TypeOrganisationAgricoleBase):
    pass

class TypeOrganisationAgricole(TypeOrganisationAgricoleBase):
    id: int

    class Config:
        from_attributes = True