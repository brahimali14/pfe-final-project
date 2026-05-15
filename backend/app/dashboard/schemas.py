"""
schemas.py — Group 9 (AgriDash)
Pydantic response models for all dashboard API endpoints.

"""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


# ══════════════════════════════════════════════════════════════════════════════
# CHART RESPONSE
# Used for: Bar, Horizontal Bar, Doughnut, Pie, Line, Stacked Bar, Grouped Bar
# ══════════════════════════════════════════════════════════════════════════════

class ChartResponse(BaseModel):
    """
    Standard response for all chart endpoints.

    Example (top wilayas):
        {
            "labels":    ["Tiaret", "Batna", "Biskra"],
            "labels_ar": ["تيارت", "باتنة", "بسكرة"],
            "data":      [3.0, 2.0, 1.0],
            "data2":     null,
            "unit":      "exploitations",
            "unit_ar":   "مستثمرة",
            "alert":     false,
            "meta":      {"count": 3}
        }
    """

    labels:    list[str]                  = Field(..., description="French labels")
    labels_ar: list[str]                  = Field(..., description="Arabic labels")
    data:      list[float]                = Field(..., description="Primary data series")
    data2:     Optional[list[float]]      = Field(None,  description="Secondary series (grouped/stacked)")
    unit:      str                        = Field("",    description="Unit label in French")
    unit_ar:   str                        = Field("",    description="Unit label in Arabic")
    alert:     bool                       = Field(False, description="True when KPI crosses alert threshold")
    meta:      dict                       = Field(default_factory=dict, description="Extra metadata")


# ══════════════════════════════════════════════════════════════════════════════
# KPI ITEMS & RESPONSE
# Used for: summary cards at the top of each dashboard section
# ══════════════════════════════════════════════════════════════════════════════

class KpiItem(BaseModel):
    """
    A single KPI metric displayed in a card.

    Fields:
        key      → machine key for JS lookup (e.g. "pct_irrigue")
        value_fr → formatted display value in French (e.g. "18.5 %")
        value_ar → formatted display value in Arabic (e.g. "١٨٫٥ ٪")
        numeric  → raw numeric value for threshold comparison in JS
        alert    → True when numeric crosses the alert threshold
        unit     → optional unit suffix (e.g. "Ha", "%", "têtes")
        unit_ar  → optional unit suffix in Arabic
    """

    key:      str   = Field(..., description="Machine-readable key")
    label_fr: str   = Field("",  description="Human-readable label in French")
    label_ar: str   = Field("",  description="Human-readable label in Arabic")
    value_fr: str   = Field(..., description="Formatted display value (FR)")
    value_ar: str   = Field(..., description="Formatted display value (AR)")
    numeric:  float = Field(..., description="Raw numeric for JS threshold logic")
    alert:    bool  = Field(False, description="True when threshold crossed")
    unit:     str   = Field("",   description="Unit suffix (FR)")
    unit_ar:  str   = Field("",   description="Unit suffix (AR)")


class KpiResponse(BaseModel):
    """
    Response for /kpis endpoints — a list of KpiItem cards.

    Example:
        {
            "items": [
                {
                    "key":      "total_exploitations",
                    "value_fr": "17",
                    "value_ar": "١٧",
                    "numeric":  17.0,
                    "alert":    false,
                    "unit":     "exploitations",
                    "unit_ar":  "مستثمرة"
                },
                ...
            ]
        }
    """

    items: list[KpiItem] = Field(default_factory=list)
    meta: dict = Field(default_factory=dict, description="Extra metadata")


# ══════════════════════════════════════════════════════════════════════════════
# HELPER: Empty / error fallback constructors
# Convenience functions so services can return a safe empty response on error.
# ══════════════════════════════════════════════════════════════════════════════

def empty_chart(error: str = "") -> ChartResponse:
    """Return an empty ChartResponse for use in except blocks."""
    meta: dict = {"error": error} if error else {}
    return ChartResponse(
        labels=[],
        labels_ar=[],
        data=[],
        alert=False,
        meta=meta,
    )


def empty_kpi(error: str = "") -> KpiResponse:
    """Return an empty KpiResponse for use in except blocks."""
    return KpiResponse(items=[])
