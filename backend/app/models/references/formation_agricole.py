from sqlalchemy import Column, Integer, String
from app.config.database import Base


class FormationAgricole(Base):
    __tablename__ = "formation_agricole"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(100), nullable=False)
    nom_ar = Column(String(100))


