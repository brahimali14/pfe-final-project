from pydantic import BaseModel
from typing import Optional

class TypeCreditBancaireBase(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None

class TypeCreditBancaireCreate(TypeCreditBancaireBase):
    pass

class TypeCreditBancaireUpdate(TypeCreditBancaireBase):
    pass

class TypeCreditBancaire(TypeCreditBancaireBase):
    id: int

    class Config:
        from_attributes = True