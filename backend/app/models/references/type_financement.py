from sqlalchemy import Column, Integer, String
from app.config.database import Base

class TypeFinancement(Base):
    __tablename__ = "type_financement"

    id = Column(Integer, primary_key=True)
    nom_fr = Column(String(150))
    nom_ar = Column(String(150))