from sqlalchemy import Column, Integer, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class Superficie(Base):
    __tablename__ = "superficies"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_superficie_id = Column(Integer, ForeignKey("type_superficie.id"), primary_key=True)
    surface_sec = Column(DECIMAL(12,2))
    surface_irrigue = Column(DECIMAL(12,2))

    recensement = relationship("Recensement", backref="superficies")
    type_superficie = relationship("TypeSuperficie", backref="superficies")