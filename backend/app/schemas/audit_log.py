from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AuditLogRead(BaseModel):
    id: int
    entity_type: str
    entity_id: int
    action: str
    user_id: int | None = None
    timestamp: datetime
    before_data: dict[str, Any] | None = None
    after_data: dict[str, Any] | None = None
    user_display_name: str | None = None
    user_email: str | None = None

    class Config:
        from_attributes = True
