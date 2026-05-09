from sqlalchemy import Column, Integer, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class Culture(Base):
    __tablename__ = "cultures"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_culture_id = Column(Integer, ForeignKey("type_culture.id"), primary_key=True)
    surface_sec = Column(DECIMAL(12,2))
    surface_irrigue = Column(DECIMAL(12,2))
    surface_intercalaire = Column(DECIMAL(12,2))

    recensement = relationship("Recensement", backref="cultures")
    type_culture = relationship("TypeCulture", backref="cultures")

class Arbre(Base):
    __tablename__ = "arbres"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_arbre_id = Column(Integer, ForeignKey("type_arbre.id"), primary_key=True)
    nombre = Column(Integer)

    recensement = relationship("Recensement", backref="arbres")
    type_arbre = relationship("TypeArbre", backref="arbres")