from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP
from sqlalchemy.orm import relationship
from app.config.database import Base
from sqlalchemy.sql import func

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    nom_fr = Column(String(100), nullable=False)
    nom_ar = Column(String(100))
    prenom_fr = Column(String(100), nullable=False)
    prenom_ar = Column(String(100))
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    tel = Column(String(30))
    status = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationship to login attempts
    login_attempts = relationship("UserLoginAttempt", back_populates="user")