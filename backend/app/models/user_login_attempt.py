"""User Login Attempt Tracking Model"""
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.config.database import Base


class UserLoginAttempt(Base):
    """Records login attempts (successful and failed) for audit and security monitoring."""
    
    __tablename__ = "user_login_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    email = Column(String(255), nullable=False, index=True)
    role_name = Column(String(100), nullable=True)  # Role name for successful logins
    login_status = Column(String(50), nullable=False, index=True)  # 'success', 'failed_password', etc.
    ip_address = Column(String(64), nullable=True, index=True)
    user_agent = Column(Text, nullable=True)
    device_name = Column(String(255), nullable=True)
    attempt_reason = Column(String(255), nullable=True)  # e.g., "Invalid password"
    created_at = Column(DateTime, default=datetime.utcnow, index=True, nullable=False)

    # Relationship
    user = relationship("User", back_populates="login_attempts")

    class Config:
        from_attributes = True
