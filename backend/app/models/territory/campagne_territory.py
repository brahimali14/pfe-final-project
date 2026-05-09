from sqlalchemy import Column, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from app.config.database import Base


class CampagneTerritory(Base):
    """Links a census campaign to specific wilayas.

    A campaign with NO entries here is considered national (visible everywhere).
    A campaign WITH entries is only visible to users whose territory includes
    one of those wilayas.
    """

    __tablename__ = "campagne_territories"

    id = Column(Integer, primary_key=True)
    campagne_id = Column(
        Integer,
        ForeignKey("recensement_campagne.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    wilaya_id = Column(
        Integer,
        ForeignKey("wilayas.id", ondelete="CASCADE"),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint("campagne_id", "wilaya_id", name="uq_campagne_wilaya"),
    )

    campagne = relationship("RecensementCampagne", backref="campagne_territories")
    wilaya = relationship("Wilaya")
