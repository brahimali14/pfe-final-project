import logging
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import inspect
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog

logger = logging.getLogger(__name__)


class AuditService:
    @staticmethod
    def _to_json_safe(value: Any) -> Any:
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        if isinstance(value, Decimal):
            return float(value)
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        if isinstance(value, dict):
            return {str(k): AuditService._to_json_safe(v) for k, v in value.items()}
        if isinstance(value, (list, tuple, set)):
            return [AuditService._to_json_safe(v) for v in value]
        return str(value)

    @staticmethod
    def model_to_dict(model_obj: Any) -> dict[str, Any] | None:
        if model_obj is None:
            return None
        try:
            mapper = inspect(model_obj.__class__)
            payload: dict[str, Any] = {}
            for column in mapper.columns:
                payload[column.key] = AuditService._to_json_safe(getattr(model_obj, column.key))
            return payload
        except Exception:
            logger.exception("Failed to serialize model for audit log")
            return None

    @staticmethod
    def log_mutation(
        db: Session,
        entity_type: str,
        entity_id: int,
        action: str,
        user_id: int | None,
        before_data: dict[str, Any] | None,
        after_data: dict[str, Any] | None,
    ) -> None:
        entry = AuditLog(
            entity_type=entity_type,
            entity_id=int(entity_id),
            action=action,
            user_id=int(user_id) if user_id is not None else None,
            before_data=AuditService._to_json_safe(before_data),
            after_data=AuditService._to_json_safe(after_data),
        )
        db.add(entry)

    @staticmethod
    def get_logs(
        db: Session,
        skip: int = 0,
        limit: int = 200,
        entity_type: str | None = None,
        user_id: int | None = None,
        action: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> list[AuditLog]:
        query = db.query(AuditLog)

        if entity_type:
            query = query.filter(AuditLog.entity_type == entity_type)
        if user_id is not None:
            query = query.filter(AuditLog.user_id == user_id)
        if action:
            query = query.filter(AuditLog.action == action)
        if date_from is not None:
            query = query.filter(AuditLog.timestamp >= date_from)
        if date_to is not None:
            query = query.filter(AuditLog.timestamp <= date_to)

        skip = max(int(skip or 0), 0)
        limit = max(min(int(limit or 200), 1000), 1)

        return query.order_by(AuditLog.timestamp.desc(), AuditLog.id.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_logs_for_entity(
        db: Session,
        entity_type: str,
        entity_id: int,
        skip: int = 0,
        limit: int = 200,
    ) -> list[AuditLog]:
        skip = max(int(skip or 0), 0)
        limit = max(min(int(limit or 200), 1000), 1)
        return (
            db.query(AuditLog)
            .filter(AuditLog.entity_type == entity_type, AuditLog.entity_id == int(entity_id))
            .order_by(AuditLog.timestamp.desc(), AuditLog.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
