from pydantic import BaseModel
from typing import Optional

class TypeFinancementBase(BaseModel):
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None

class TypeFinancementCreate(TypeFinancementBase):
    pass

class TypeFinancementUpdate(TypeFinancementBase):
    pass

class TypeFinancement(TypeFinancementBase):
    id: int

    class Config:
        from_attributes = True