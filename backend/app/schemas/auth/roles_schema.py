from pydantic import BaseModel

class RoleBase(BaseModel):
    name: str
    description_fr: str | None
    description_ar: str | None

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    name: str | None
    description_fr: str | None
    description_ar: str | None

class Role(RoleBase):
    id: int

    class Config:
        from_attributes = True