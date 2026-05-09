from pydantic import BaseModel

class EtablissementProximiteBase(BaseModel):
    recensement_id: int
    type_etablissement_id: int

class EtablissementProximiteCreate(EtablissementProximiteBase):
    pass

class EtablissementProximiteUpdate(BaseModel):
    pass

class EtablissementProximite(EtablissementProximiteBase):
    class Config:
        from_attributes = True

class EcoulementProduitBase(BaseModel):
    recensement_id: int
    type_ecoulement_id: int

class EcoulementProduitCreate(EcoulementProduitBase):
    pass

class EcoulementProduitUpdate(BaseModel):
    pass

class EcoulementProduit(EcoulementProduitBase):
    class Config:
        from_attributes = True

class MarcheProduitBase(BaseModel):
    recensement_id: int
    type_marche_id: int

class MarcheProduitCreate(MarcheProduitBase):
    pass

class MarcheProduitUpdate(BaseModel):
    pass

class MarcheProduit(MarcheProduitBase):
    class Config:
        from_attributes = True

class OrganisationAgricoleBase(BaseModel):
    recensement_id: int
    type_organisation_id: int

class OrganisationAgricoleCreate(OrganisationAgricoleBase):
    pass

class OrganisationAgricoleUpdate(BaseModel):
    pass

class OrganisationAgricole(OrganisationAgricoleBase):
    class Config:
        from_attributes = True