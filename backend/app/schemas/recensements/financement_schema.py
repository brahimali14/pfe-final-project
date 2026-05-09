from pydantic import BaseModel

class FinancementBase(BaseModel):
    recensement_id: int
    type_financement_id: int

class FinancementCreate(FinancementBase):
    pass

class FinancementUpdate(BaseModel):
    pass

class Financement(FinancementBase):
    class Config:
        from_attributes = True

class CreditBancaireBase(BaseModel):
    recensement_id: int
    type_credit_id: int

class CreditBancaireCreate(CreditBancaireBase):
    pass

class CreditBancaireUpdate(BaseModel):
    pass

class CreditBancaire(CreditBancaireBase):
    class Config:
        from_attributes = True

class SoutienPublicBase(BaseModel):
    recensement_id: int
    type_soutien_id: int

class SoutienPublicCreate(SoutienPublicBase):
    pass

class SoutienPublicUpdate(BaseModel):
    pass

class SoutienPublic(SoutienPublicBase):
    class Config:
        from_attributes = True