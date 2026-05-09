from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.config.database import Base


class SourceEnergieType(Base):
    __tablename__ = "source_energie_type"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))

    # Relationship
    exploitations = relationship("SourceEnergie", back_populates="source_energie_type")


