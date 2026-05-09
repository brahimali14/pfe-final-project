from pydantic import BaseModel

class AssuranceAgricoleBase(BaseModel):
    recensement_id: int
    type_assurance_id: int

class AssuranceAgricoleCreate(AssuranceAgricoleBase):
    pass

class AssuranceAgricoleUpdate(BaseModel):
    pass

class AssuranceAgricole(AssuranceAgricoleBase):
    class Config:
        from_attributes = True