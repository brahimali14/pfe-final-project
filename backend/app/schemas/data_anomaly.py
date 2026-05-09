from datetime import datetime

from pydantic import BaseModel


class DataAnomalyRead(BaseModel):
    id: int
    exploitation_id: int
    anomaly_type: str
    severity: str
    message: str
    detected_by: str
    supervisor_reviewed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DataAnomalyReviewUpdate(BaseModel):
    supervisor_reviewed: bool = True
