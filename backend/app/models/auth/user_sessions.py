from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, TIMESTAMP, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.config.database import Base


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(String(36), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    refresh_token_hash = Column(String(128), nullable=False, unique=True)
    refresh_token_expires_at = Column(TIMESTAMP, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    last_used_at = Column(TIMESTAMP)
    revoked_at = Column(TIMESTAMP)
    ip_address = Column(String(64))
    user_agent = Column(Text)
    device_name = Column(String(150))
    is_active = Column(Boolean, default=True, nullable=False)

    user = relationship("User", backref="sessions")
