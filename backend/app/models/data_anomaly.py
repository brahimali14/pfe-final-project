from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.config.database import Base


class DataAnomaly(Base):
    __tablename__ = "data_anomalies"

    id = Column(Integer, primary_key=True, index=True)
    exploitation_id = Column(Integer, ForeignKey("exploitations.id", ondelete="CASCADE"), nullable=False, index=True)
    anomaly_type = Column(String(50), nullable=False, index=True)
    severity = Column(String(10), nullable=False, index=True)
    message = Column(Text, nullable=False)
    detected_by = Column(String(50), nullable=False)
    supervisor_reviewed = Column(Boolean, nullable=False, default=False, server_default="false", index=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now(), index=True)

    exploitation = relationship("Exploitation", backref="data_anomalies")
