from sqlalchemy import BigInteger, Column, DateTime, Text, func
from sqlalchemy.dialects.postgresql import JSONB

from app.config.database import Base


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    entity_type = Column(Text, nullable=False, index=True)
    entity_id = Column(BigInteger, nullable=False, index=True)
    action = Column(Text, nullable=False)
    user_id = Column(BigInteger, nullable=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    before_data = Column(JSONB, nullable=True)
    after_data = Column(JSONB, nullable=True)
