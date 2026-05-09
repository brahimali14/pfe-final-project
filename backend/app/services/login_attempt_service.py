"""Service for User Login Attempt tracking and querying"""
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import and_, desc, func, select
from sqlalchemy.orm import Session

from app.models.user_login_attempt import UserLoginAttempt
from app.schemas.user_login_attempt_schema import (
    LoginAttemptFilterParams,
    UserLoginAttemptCreate,
    UserLoginAttemptResponse,
)


class LoginAttemptService:
    """Service for managing and querying user login attempts."""

    @staticmethod
    def log_login_attempt(
        db: Session,
        email: str,
        login_status: str,
        user_id: Optional[int] = None,
        role_name: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        device_name: Optional[str] = None,
        attempt_reason: Optional[str] = None,
    ) -> UserLoginAttempt:
        """Log a login attempt (successful or failed)."""
        attempt = UserLoginAttempt(
            user_id=user_id,
            email=email,
            role_name=role_name,
            login_status=login_status,
            ip_address=ip_address,
            user_agent=user_agent,
            device_name=device_name,
            attempt_reason=attempt_reason,
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)
        return attempt

    @staticmethod
    def get_login_attempts(
        db: Session, filters: LoginAttemptFilterParams
    ) -> tuple[List[UserLoginAttemptResponse], int]:
        """
        Query login attempts with filtering and pagination.
        Returns: (list of attempts, total count)
        """
        query = select(UserLoginAttempt)

        # Apply filters
        conditions = []
        
        if filters.user_id:
            conditions.append(UserLoginAttempt.user_id == filters.user_id)
        
        if filters.email:
            conditions.append(UserLoginAttempt.email.ilike(f"%{filters.email}%"))
        
        if filters.role_name:
            conditions.append(UserLoginAttempt.role_name == filters.role_name)
        
        if filters.login_status:
            conditions.append(UserLoginAttempt.login_status == filters.login_status)
        
        if filters.ip_address:
            conditions.append(UserLoginAttempt.ip_address == filters.ip_address)
        
        if filters.start_date:
            conditions.append(UserLoginAttempt.created_at >= filters.start_date)
        
        if filters.end_date:
            conditions.append(UserLoginAttempt.created_at <= filters.end_date)

        if conditions:
            query = query.where(and_(*conditions))

        # Get total count
        count_query = select(func.count(UserLoginAttempt.id))
        if conditions:
            count_query = count_query.where(and_(*conditions))
        total_count = db.execute(count_query).scalar() or 0

        # Apply sorting and pagination
        query = query.order_by(desc(UserLoginAttempt.created_at))
        query = query.limit(filters.limit).offset(filters.offset)

        attempts = db.execute(query).scalars().all()
        return (
            [UserLoginAttemptResponse.from_orm(a) for a in attempts],
            total_count,
        )

    @staticmethod
    def get_failed_attempts(
        db: Session, start_date: Optional[datetime] = None, ip_address: Optional[str] = None
    ) -> List[UserLoginAttempt]:
        """Get failed login attempts, optionally filtered by date and IP."""
        query = select(UserLoginAttempt).where(
            UserLoginAttempt.login_status.in_(
                ["failed_password", "failed_user_not_found", "failed_account_locked"]
            )
        )

        if start_date:
            query = query.where(UserLoginAttempt.created_at >= start_date)

        if ip_address:
            query = query.where(UserLoginAttempt.ip_address == ip_address)

        query = query.order_by(desc(UserLoginAttempt.created_at))
        return db.execute(query).scalars().all()

    @staticmethod
    def get_user_login_history(db: Session, user_id: int, limit: int = 50) -> List[UserLoginAttempt]:
        """Get login history for a specific user."""
        query = (
            select(UserLoginAttempt)
            .where(UserLoginAttempt.user_id == user_id)
            .order_by(desc(UserLoginAttempt.created_at))
            .limit(limit)
        )
        return db.execute(query).scalars().all()

    @staticmethod
    def get_suspicious_activity(
        db: Session, max_failed_attempts: int = 5, time_window_minutes: int = 15
    ) -> dict:
        """
        Detect suspicious activity:
        - Multiple failed attempts from same IP
        - Multiple failed attempts for same email
        """
        from datetime import timedelta

        cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=time_window_minutes)

        # Failed attempts by IP
        failed_by_ip = (
            db.execute(
                select(
                    UserLoginAttempt.ip_address,
                    func.count(UserLoginAttempt.id).label("count"),
                )
                .where(
                    and_(
                        UserLoginAttempt.login_status.in_(
                            ["failed_password", "failed_user_not_found"]
                        ),
                        UserLoginAttempt.created_at >= cutoff_time,
                        UserLoginAttempt.ip_address.isnot(None),
                    )
                )
                .group_by(UserLoginAttempt.ip_address)
                .having(func.count(UserLoginAttempt.id) >= max_failed_attempts)
            )
            .all()
        )

        # Failed attempts by email
        failed_by_email = (
            db.execute(
                select(
                    UserLoginAttempt.email,
                    func.count(UserLoginAttempt.id).label("count"),
                )
                .where(
                    and_(
                        UserLoginAttempt.login_status.in_(
                            ["failed_password", "failed_user_not_found"]
                        ),
                        UserLoginAttempt.created_at >= cutoff_time,
                    )
                )
                .group_by(UserLoginAttempt.email)
                .having(func.count(UserLoginAttempt.id) >= max_failed_attempts)
            )
            .all()
        )

        return {
            "suspicious_ips": [{"ip": ip, "failed_count": count} for ip, count in failed_by_ip],
            "suspicious_emails": [
                {"email": email, "failed_count": count} for email, count in failed_by_email
            ],
        }
