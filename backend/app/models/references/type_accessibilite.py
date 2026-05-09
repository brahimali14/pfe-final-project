from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.config.database import Base


class TypeAccessibilite(Base):
    __tablename__ = "type_accessibilite"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))

    # Relationship
    exploitations = relationship("ExploitationAccessibilite", back_populates="accessibilite")


