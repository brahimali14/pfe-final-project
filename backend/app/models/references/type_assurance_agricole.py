from sqlalchemy import Column, Integer, String
from app.config.database import Base

class TypeAssuranceAgricole(Base):
    __tablename__ = "type_assurance_agricole"

    id = Column(Integer, primary_key=True)
    nom_fr = Column(String(150))
    nom_ar = Column(String(150))