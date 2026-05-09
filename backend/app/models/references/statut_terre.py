from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.config.database import Base


class StatutTerre(Base):
    __tablename__ = "statut_terre"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(200), nullable=False)
    nom_ar = Column(String(200))

    # Relationship
    blocks = relationship("Block", back_populates="statut_terre")


