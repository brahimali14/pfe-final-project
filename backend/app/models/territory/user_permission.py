from sqlalchemy import Boolean, Column, ForeignKey, Integer, JSON
from sqlalchemy.orm import relationship

from app.config.database import Base


class UserPermission(Base):
    """Dynamic additive permissions for a user.

    These are strictly ADDITIVE (unlock extra capabilities) or RESTRICTIVE
    (limit data scope). They must NEVER elevate the user's role level.

    Fields:
    - can_export: allow CSV/Excel export
    - can_view_statistics: allow dashboard statistics access
    - max_dossiers_per_day: daily census file quota (NULL = unlimited)
    - campaign_ids: list of allowed campaign IDs (NULL = all campaigns)
    """

    __tablename__ = "user_permissions"

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    can_export = Column(Boolean, default=False, nullable=False)
    can_view_statistics = Column(Boolean, default=False, nullable=False)
    max_dossiers_per_day = Column(Integer, nullable=True)  # NULL = unlimited
    campaign_ids = Column(JSON, nullable=True)  # list[int] | NULL (NULL = all)

    user = relationship("User", backref="user_permission", uselist=False)
