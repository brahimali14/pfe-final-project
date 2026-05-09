"""API Router for User Login Attempt monitoring"""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.rbac import LOGIN_MONITORING_ROLES, RoleEnum
from app.dependencies.auth import get_current_user, require_roles
from app.models.auth.users import User
from app.schemas.user_login_attempt_schema import (
    LoginAttemptFilterParams,
    UserLoginAttemptResponse,
)
from app.services.login_attempt_service import LoginAttemptService

router = APIRouter(prefix="/login-monitoring", tags=["login-monitoring"])


@router.get("/attempts", response_model=dict)
def get_login_attempts(
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    email: Optional[str] = Query(None, description="Filter by email"),
    role_name: Optional[str] = Query(None, description="Filter by role"),
    login_status: Optional[str] = Query(None, description="Filter by status"),
    ip_address: Optional[str] = Query(None, description="Filter by IP address"),
    start_date: Optional[datetime] = Query(None, description="From date"),
    end_date: Optional[datetime] = Query(None, description="To date"),
    limit: int = Query(100, gt=0, le=1000),
    offset: int = Query(0, ge=0),
    _: User = Depends(require_roles(*LOGIN_MONITORING_ROLES)),
    db: Session = Depends(get_db),
):
    """
    Get login attempts with filtering.
    Requires: admin or supervisor role.
    """
    filters = LoginAttemptFilterParams(
        user_id=user_id,
        email=email,
        role_name=role_name,
        login_status=login_status,
        ip_address=ip_address,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )

    attempts, total_count = LoginAttemptService.get_login_attempts(db, filters)

    return {
        "data": attempts,
        "total": total_count,
        "limit": limit,
        "offset": offset,
    }


@router.get("/suspicious-activity", response_model=dict)
def get_suspicious_activity(
    max_failed_attempts: int = Query(5, ge=1),
    time_window_minutes: int = Query(15, ge=1),
    _: User = Depends(require_roles(RoleEnum.ADMIN)),
    db: Session = Depends(get_db),
):
    """
    Get suspicious activity (multiple failed attempts).
    Requires: admin role.
    """
    activity = LoginAttemptService.get_suspicious_activity(
        db, max_failed_attempts=max_failed_attempts, time_window_minutes=time_window_minutes
    )

    return activity


@router.get("/user/{user_id}/history", response_model=list)
def get_user_login_history(
    user_id: int,
    limit: int = Query(50, gt=0, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get login history for a specific user.
    Requires: admin, supervisor, or the user themselves.
    """
    # Users can view their own history; admins/supervisors can view anyone's
    if current_user.id != user_id:
        from app.services.auth_service import AuthService
        user_roles = AuthService.get_user_roles(db, current_user.id)
        if not any(r in LOGIN_MONITORING_ROLES for r in user_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view your own login history",
            )

    attempts = LoginAttemptService.get_user_login_history(db, user_id, limit=limit)
    return [UserLoginAttemptResponse.from_orm(a) for a in attempts]


@router.get("/stats", response_model=dict)
def get_login_stats(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    _: User = Depends(require_roles(*LOGIN_MONITORING_ROLES)),
    db: Session = Depends(get_db),
):
    """
    Get login statistics (success/failure rates, top IPs, etc).
    Requires: admin or supervisor role.
    """
    from app.models.user_login_attempt import UserLoginAttempt

    query = select(UserLoginAttempt)
    if start_date:
        query = query.where(UserLoginAttempt.created_at >= start_date)
    if end_date:
        query = query.where(UserLoginAttempt.created_at <= end_date)

    attempts_in_range = db.execute(query).scalars().all()

    stats = {
        "total_attempts": len(attempts_in_range),
        "successful_logins": len([a for a in attempts_in_range if a.login_status == "success"]),
        "failed_attempts": len(
            [a for a in attempts_in_range if a.login_status.startswith("failed")]
        ),
        "unique_users": len(set(a.user_id for a in attempts_in_range if a.user_id)),
        "unique_ips": len(set(a.ip_address for a in attempts_in_range if a.ip_address)),
    }

    if stats["total_attempts"] > 0:
        stats["success_rate"] = round(
            (stats["successful_logins"] / stats["total_attempts"]) * 100, 2
        )
    else:
        stats["success_rate"] = 0

    return stats
