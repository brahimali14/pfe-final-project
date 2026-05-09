from sqlalchemy import Column, Integer, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class Batiment(Base):
    __tablename__ = "batiments"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_batiment_id = Column(Integer, ForeignKey("type_batiment.id"), primary_key=True)
    nombre = Column(Integer)
    surface = Column(DECIMAL(12,2))

    recensement = relationship("Recensement", backref="batiments")
    type_batiment = relationship("TypeBatiment", backref="batiments")

class Materiel(Base):
    __tablename__ = "materiels"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_materiel_id = Column(Integer, ForeignKey("type_materiel.id"), primary_key=True)
    nombre = Column(Integer)

    recensement = relationship("Recensement", backref="materiels")
    type_materiel = relationship("TypeMateriel", backref="materiels")

class MainOeuvre(Base):
    __tablename__ = "main_oeuvre"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_travail_id = Column(Integer, ForeignKey("type_travail.id"), primary_key=True)
    sexe_id = Column(Integer, ForeignKey("sexe.id"), primary_key=True)
    type_temps_id = Column(Integer, ForeignKey("type_temps_travail.id"), primary_key=True)
    nb = Column(Integer)

    recensement = relationship("Recensement", backref="main_oeuvre")
    type_travail = relationship("TypeTravail", backref="main_oeuvre")
    sexe = relationship("Sexe", backref="main_oeuvre")
    type_temps = relationship("TypeTempsTravail", backref="main_oeuvre")

class MenageAgricole(Base):
    __tablename__ = "menage_agricole"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    nb_personnes = Column(Integer)
    nb_adultes = Column(Integer)
    nb_enfants = Column(Integer)

    recensement = relationship("Recensement", backref="menage_agricole")