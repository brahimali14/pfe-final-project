from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.config.database import Base


class TypeActivite(Base):
    __tablename__ = "type_activite"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(100), nullable=False)
    nom_ar = Column(String(100))

    # Relationship
    exploitations = relationship("Exploitation", back_populates="activite_exploitation")


