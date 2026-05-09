from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DossierWorkflowTransitionBase(BaseModel):
    from_status_id: Optional[int] = None
    to_status_id: int
    notes: Optional[str] = None


class DossierWorkflowTransitionCreate(DossierWorkflowTransitionBase):
    pass


class DossierWorkflowTransition(DossierWorkflowTransitionBase):
    id: int
    recensement_id: int
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class DossierWorkflowHistory(BaseModel):
    """Complete workflow history for a census folder"""
    current_status_id: int
    current_status_fr: str
    transitions: list[DossierWorkflowTransition]
