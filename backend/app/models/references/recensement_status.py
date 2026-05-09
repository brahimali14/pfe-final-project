from sqlalchemy import Column, Integer, String
from app.config.database import Base


class RecensementStatus(Base):
    __tablename__ = "recensement_status"

    id = Column(Integer, primary_key=True, index=True)
    nom_fr = Column(String(50), nullable=False)
    nom_ar = Column(String(50))


