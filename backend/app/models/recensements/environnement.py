from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class EtablissementProximite(Base):
    __tablename__ = "etablissements_proximite"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_etablissement_id = Column(Integer, ForeignKey("type_etablissement_proximite.id"), primary_key=True)

    recensement = relationship("Recensement", backref="etablissements_proximite")
    type_etablissement = relationship("TypeEtablissementProximite", backref="etablissements_proximite")

class EcoulementProduit(Base):
    __tablename__ = "ecoulements_produits"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_ecoulement_id = Column(Integer, ForeignKey("type_ecoulement.id"), primary_key=True)

    recensement = relationship("Recensement", backref="ecoulements_produits")
    type_ecoulement = relationship("TypeEcoulement", backref="ecoulements_produits")

class MarcheProduit(Base):
    __tablename__ = "marches_produits"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_marche_id = Column(Integer, ForeignKey("type_marche.id"), primary_key=True)

    recensement = relationship("Recensement", backref="marches_produits")
    type_marche = relationship("TypeMarche", backref="marches_produits")

class OrganisationAgricole(Base):
    __tablename__ = "organisations_agricoles"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_organisation_id = Column(Integer, ForeignKey("type_organisation_agricole.id"), primary_key=True)

    recensement = relationship("Recensement", backref="organisations_agricoles")
    type_organisation = relationship("TypeOrganisationAgricole", backref="organisations_agricoles")