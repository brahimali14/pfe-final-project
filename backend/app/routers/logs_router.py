import logging
from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.dependencies.auth import get_current_user
from app.models.auth.users import User

router = APIRouter(prefix="", tags=["logs"])
logger = logging.getLogger("frontend.logs")


class FrontendLogPayload(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    stack: str | None = None
    url: str | None = None
    userAgent: str | None = None
    timestamp: str | None = None
    user_id: int | None = None
    context: str | None = None
    extra: dict[str, Any] | None = None


@router.post("/logs/")
def collect_frontend_log(
    payload: FrontendLogPayload,
    current_user: User = Depends(get_current_user),
):
    logger.error(
        "[frontend] message=%s url=%s user_id=%s context=%s stack=%s",
        payload.message,
        payload.url,
        payload.user_id,
        payload.context,
        payload.stack,
    )
    return {"status": "logged"}
