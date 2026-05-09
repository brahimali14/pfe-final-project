from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class AssuranceAgricole(Base):
    __tablename__ = "assurances_agricoles"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_assurance_id = Column(Integer, ForeignKey("type_assurance_agricole.id"), primary_key=True)

    recensement = relationship("Recensement", backref="assurances_agricoles")
    type_assurance = relationship("TypeAssuranceAgricole", backref="assurances_agricoles")