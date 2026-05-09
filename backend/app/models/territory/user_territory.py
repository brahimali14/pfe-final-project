from sqlalchemy import CheckConstraint, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.config.database import Base


class UserTerritory(Base):
    """Assigns a territory scope (wilaya or commune) to a user.

    Constraints:
    - scope_type='wilaya'  → wilaya_id required, commune_id must be NULL
    - scope_type='commune' → commune_id required, wilaya_id is optional
      (kept as reference to parent wilaya; may be NULL for communes already
       reachable via a wilaya-level entry)
    """

    __tablename__ = "user_territories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    scope_type = Column(String(20), nullable=False)  # 'wilaya' | 'commune'
    wilaya_id = Column(
        Integer, ForeignKey("wilayas.id", ondelete="CASCADE"), nullable=True
    )
    commune_id = Column(
        Integer, ForeignKey("communes.id", ondelete="CASCADE"), nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "(scope_type = 'wilaya' AND wilaya_id IS NOT NULL AND commune_id IS NULL) OR "
            "(scope_type = 'commune' AND commune_id IS NOT NULL)",
            name="chk_user_territory_scope_coherence",
        ),
    )

    user = relationship("User", backref="territories")
    wilaya = relationship("Wilaya")
    commune = relationship("Commune")
