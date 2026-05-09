from sqlalchemy import Column, Integer, DECIMAL, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class OuvrageEau(Base):
    __tablename__ = "ouvrages_eau"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_ouvrage_id = Column(Integer, ForeignKey("type_ouvrage_eau.id"), primary_key=True)
    nombre = Column(Integer)

    recensement = relationship("Recensement", backref="ouvrages_eau")
    type_ouvrage = relationship("TypeOuvrageEau", backref="ouvrages_eau")

class Irrigation(Base):
    __tablename__ = "irrigation"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    mode_irrigation_id = Column(Integer, ForeignKey("mode_irrigation.id"), primary_key=True)
    surface = Column(DECIMAL(12,2))

    recensement = relationship("Recensement", backref="irrigation")
    mode_irrigation = relationship("ModeIrrigation", backref="irrigation")

class Intrant(Base):
    __tablename__ = "intrants"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    semences_selectionnees = Column(Boolean)
    semences_certifiees = Column(Boolean)
    bio = Column(Boolean)
    semences_ferme = Column(Boolean)
    engrais_azotes = Column(Boolean)
    engrais_phosphates = Column(Boolean)
    engrais_mineraux = Column(Boolean)
    fumier_organique = Column(Boolean)
    produits_phytosanitaires = Column(Boolean)

    recensement = relationship("Recensement", backref="intrants")