from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.config.database import Base


class TypeBatiment(Base):
    __tablename__ = "type_batiment"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))
    categorie_id = Column(Integer, ForeignKey('categorie_batiment.id'), nullable=False)

    # Relationship with categorie_batiment
    categorie = relationship("CategorieBatiment", back_populates="types_batiment")


