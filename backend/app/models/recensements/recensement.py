from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.config.database import Base
from datetime import datetime

class RecensementCampagne(Base):
    __tablename__ = "recensement_campagne"

    id = Column(Integer, primary_key=True)
    nom_fr = Column(String(150), nullable=False)
    nom_ar = Column(String(150))
    annee = Column(Integer, nullable=False, unique=True, index=True)
    date_debut = Column(Date)
    date_fin = Column(Date)
    description_fr = Column(String(500))
    description_ar = Column(String(500))
    statut = Column(String(50), default='preparation', nullable=False)  # preparation, active, clotured
    created_by_user_id = Column(Integer, ForeignKey("users.id"), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    created_by = relationship("User", foreign_keys=[created_by_user_id], backref="campagnes_created")

class Recensement(Base):
    __tablename__ = "recensements"

    id = Column(Integer, primary_key=True)

    campagne_id = Column(Integer, ForeignKey("recensement_campagne.id"), nullable=False)
    exploitation_id = Column(Integer, ForeignKey("exploitations.id"), nullable=False)

    recenseur_id = Column(Integer, ForeignKey("users.id"))
    controleur_id = Column(Integer, ForeignKey("users.id"))

    date_recensement = Column(Date)
    date_controle = Column(Date)

    status_id = Column(Integer, ForeignKey("recensement_status.id"))

    campagne = relationship("RecensementCampagne", backref="recensements")

    exploitation = relationship("Exploitation", backref="recensements")

    recenseur = relationship(
        "User",
        foreign_keys=[recenseur_id],
        backref="recensements_as_recenseur"
    )

    controleur = relationship(
        "User",
        foreign_keys=[controleur_id],
        backref="recensements_as_controleur"
    )

    status = relationship("RecensementStatus", backref="recensements")