from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.config.database import Base
from datetime import datetime


class DossierWorkflowTransition(Base):
    """Audit trail for census folder status transitions"""
    __tablename__ = "dossier_workflow_transitions"

    id = Column(Integer, primary_key=True, index=True)
    
    # Relationship
    recensement_id = Column(Integer, ForeignKey("recensements.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Status tracking
    from_status_id = Column(Integer, ForeignKey("recensement_status.id"))
    to_status_id = Column(Integer, ForeignKey("recensement_status.id"), nullable=False)
    
    # User tracking
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Notes/comments (e.g., reason for rejection)
    notes = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    recensement = relationship("Recensement", backref="workflow_transitions")
    from_status = relationship("RecensementStatus", foreign_keys=[from_status_id])
    to_status = relationship("RecensementStatus", foreign_keys=[to_status_id])
    user = relationship("User", backref="workflow_transitions")
