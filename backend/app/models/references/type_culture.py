from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.config.database import Base


class TypeCulture(Base):
    __tablename__ = "type_culture"

    id = Column(Integer, primary_key=True, index=True)
    categorie_id = Column(Integer, ForeignKey('categorie_culture.id'), nullable=False)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))

    # Relationship with categorie_culture
    categorie = relationship("CategorieCulture", back_populates="types_culture")


