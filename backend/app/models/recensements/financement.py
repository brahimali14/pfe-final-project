from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.config.database import Base

class Financement(Base):
    __tablename__ = "financements"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_financement_id = Column(Integer, ForeignKey("type_financement.id"), primary_key=True)

    recensement = relationship("Recensement", backref="financements")
    type_financement = relationship("TypeFinancement", backref="financements")

class CreditBancaire(Base):
    __tablename__ = "credit_bancaire"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_credit_id = Column(Integer, ForeignKey("type_credit_bancaire.id"), primary_key=True)

    recensement = relationship("Recensement", backref="credit_bancaire")
    type_credit = relationship("TypeCreditBancaire", backref="credit_bancaire")

class SoutienPublic(Base):
    __tablename__ = "soutien_public"

    recensement_id = Column(Integer, ForeignKey("recensements.id"), primary_key=True)
    type_soutien_id = Column(Integer, ForeignKey("type_soutien_public.id"), primary_key=True)

    recensement = relationship("Recensement", backref="soutien_public")
    type_soutien = relationship("TypeSoutienPublic", backref="soutien_public")