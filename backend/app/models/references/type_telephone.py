from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.config.database import Base


class TypeTelephone(Base):
    __tablename__ = "type_telephone"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(50), nullable=False)
    nom_ar = Column(String(50))

    # Relationship
    exploitations = relationship("Exploitation", back_populates="type_telephone")


