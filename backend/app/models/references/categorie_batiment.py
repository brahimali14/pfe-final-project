from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.config.database import Base


class CategorieBatiment(Base):
    __tablename__ = "categorie_batiment"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))

    # Relationship with type_batiment
    types_batiment = relationship("TypeBatiment", back_populates="categorie")


