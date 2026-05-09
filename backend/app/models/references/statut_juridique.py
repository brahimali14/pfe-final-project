from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.config.database import Base


class StatutJuridique(Base):
    __tablename__ = "statut_juridique"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))

    # Relationship
    exploitations = relationship("Exploitation", back_populates="statut_juridique")


