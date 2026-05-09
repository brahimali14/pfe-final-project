"""Pydantic schemas for territory and dynamic-permissions endpoints."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# UserTerritory
# ---------------------------------------------------------------------------


class TerritoryCreate(BaseModel):
    scope_type: str = Field(..., pattern="^(wilaya|commune)$")
    wilaya_id: Optional[int] = None
    commune_id: Optional[int] = None

    @field_validator("wilaya_id", "commune_id", mode="before")
    @classmethod
    def _coerce_none(cls, v: object) -> Optional[int]:
        return v if v is not None else None

    @field_validator("commune_id")
    @classmethod
    def _validate_coherence(cls, commune_id: Optional[int], info) -> Optional[int]:
        scope_type = info.data.get("scope_type")
        wilaya_id = info.data.get("wilaya_id")
        if scope_type == "wilaya" and wilaya_id is None:
            raise ValueError("wilaya_id is required when scope_type='wilaya'")
        if scope_type == "commune" and commune_id is None:
            raise ValueError("commune_id is required when scope_type='commune'")
        if scope_type == "wilaya" and commune_id is not None:
            raise ValueError("commune_id must be null when scope_type='wilaya'")
        return commune_id


class TerritoryResponse(BaseModel):
    id: int
    user_id: int
    scope_type: str
    wilaya_id: Optional[int] = None
    commune_id: Optional[int] = None

    model_config = {"from_attributes": True}


class TerritoryWithNamesResponse(BaseModel):
    """TerritoryResponse enriched with human-readable wilaya/commune names."""
    id: int
    user_id: int
    scope_type: str
    wilaya_id: Optional[int] = None
    wilaya_nom_fr: Optional[str] = None
    wilaya_nom_ar: Optional[str] = None
    commune_id: Optional[int] = None
    commune_nom_fr: Optional[str] = None
    commune_nom_ar: Optional[str] = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# UserPermission
# ---------------------------------------------------------------------------


class UserPermissionsUpdate(BaseModel):
    can_export: bool = False
    can_view_statistics: bool = False
    max_dossiers_per_day: Optional[int] = Field(None, ge=1, le=9999)
    campaign_ids: Optional[List[int]] = None


class UserPermissionsResponse(BaseModel):
    user_id: int
    can_export: bool
    can_view_statistics: bool
    max_dossiers_per_day: Optional[int] = None
    campaign_ids: Optional[List[int]] = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# CampagneTerritory
# ---------------------------------------------------------------------------


class CampagneTerritoryCreate(BaseModel):
    wilaya_id: int


class CampagneTerritoryResponse(BaseModel):
    id: int
    campagne_id: int
    wilaya_id: int

    model_config = {"from_attributes": True}
