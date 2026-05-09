from sqlalchemy import Column, Integer, String
from app.config.database import Base


class TypeOuvrageEau(Base):
    __tablename__ = "type_ouvrage_eau"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))
    categorie = Column(String(50), nullable=False)


