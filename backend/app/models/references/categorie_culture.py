from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.config.database import Base


class CategorieCulture(Base):
    __tablename__ = "categorie_culture"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))

    # Relationship with type_culture
    types_culture = relationship("TypeCulture", back_populates="categorie")


