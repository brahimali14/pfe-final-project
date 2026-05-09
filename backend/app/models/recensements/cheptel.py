from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class Cheptel(Base):
    __tablename__ = "cheptel"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    animal_type_id = Column(Integer, ForeignKey("type_animal.id"), primary_key=True)
    nombre_total = Column(Integer)
    nb_femelle = Column(Integer)

    recensement = relationship("Recensement", backref="cheptel")
    animal_type = relationship("TypeAnimal", backref="cheptel")

class Bovin(Base):
    __tablename__ = "bovins"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    categorie_bovin_id = Column(Integer, ForeignKey("categorie_bovin.id"), primary_key=True)
    nombre = Column(Integer)

    recensement = relationship("Recensement", backref="bovins")
    categorie_bovin = relationship("CategorieBovin", backref="bovins")

class Aviculture(Base):
    __tablename__ = "aviculture"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_aviculture_id = Column(Integer, ForeignKey("type_aviculture.id"), primary_key=True)
    nb_ponte = Column(Integer)
    nb_chaire = Column(Integer)

    recensement = relationship("Recensement", backref="aviculture")
    type_aviculture = relationship("TypeAviculture", backref="aviculture")

class Apiculture(Base):
    __tablename__ = "apiculture"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_ruche_id = Column(Integer, ForeignKey("type_ruche.id"), primary_key=True)
    nb_ruches_total = Column(Integer)
    nb_ruches_pleine = Column(Integer)

    recensement = relationship("Recensement", backref="apiculture")
    type_ruche = relationship("TypeRuche", backref="apiculture")