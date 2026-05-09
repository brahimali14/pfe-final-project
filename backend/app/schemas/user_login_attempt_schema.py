"""Pydantic schemas for User Login Attempt tracking"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserLoginAttemptCreate(BaseModel):
    """Schema for creating a login attempt record"""
    user_id: Optional[int] = None
    email: str
    role_name: Optional[str] = None
    login_status: str  # 'success', 'failed_password', 'failed_user_not_found', etc.
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    device_name: Optional[str] = None
    attempt_reason: Optional[str] = None


class UserLoginAttemptResponse(BaseModel):
    """Response schema for login attempt"""
    id: int
    user_id: Optional[int]
    email: str
    role_name: Optional[str]
    login_status: str
    ip_address: Optional[str]
    user_agent: Optional[str]
    device_name: Optional[str]
    attempt_reason: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class LoginAttemptFilterParams(BaseModel):
    """Query parameters for filtering login attempts"""
    user_id: Optional[int] = Field(None, description="Filter by user ID")
    email: Optional[str] = Field(None, description="Filter by email")
    role_name: Optional[str] = Field(None, description="Filter by role")
    login_status: Optional[str] = Field(None, description="Filter by login status")
    ip_address: Optional[str] = Field(None, description="Filter by IP address")
    start_date: Optional[datetime] = Field(None, description="Filter from date")
    end_date: Optional[datetime] = Field(None, description="Filter to date")
    limit: int = Field(100, gt=0, le=1000, description="Max records to return")
    offset: int = Field(0, ge=0, description="Pagination offset")
