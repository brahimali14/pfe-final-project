from sqlalchemy import Column, Integer, String
from app.config.database import Base


class TypeAssurance(Base):
    __tablename__ = "type_assurance"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(50), nullable=False)
    nom_ar = Column(String(50))


