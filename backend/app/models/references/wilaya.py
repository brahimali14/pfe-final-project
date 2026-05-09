from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.config.database import Base


class Wilaya(Base):
    __tablename__ = "wilayas"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))
    geom = Column(String)

    # Relationship with communes
    communes = relationship("Commune", back_populates="wilaya")

