from sqlalchemy import Column, Integer, String
from app.config.database import Base


class TypeMateriel(Base):
    __tablename__ = "type_materiel"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))


