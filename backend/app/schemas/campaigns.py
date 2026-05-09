from typing import Literal, Optional
from datetime import date
from pydantic import BaseModel, field_validator, model_validator


class RecensementCampagneBase(BaseModel):
    nom_fr: str
    nom_ar: Optional[str] = None
    annee: int
    date_debut: Optional[date] = None
    date_fin: Optional[date] = None
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    statut: str = "preparation"  # preparation, active, clotured

    @field_validator("annee")
    @classmethod
    def validate_annee(cls, v: int) -> int:
        if not (2000 <= v <= 2100):
            raise ValueError("L'année doit être comprise entre 2000 et 2100")
        return v

    @model_validator(mode="after")
    def validate_dates_coherence(self) -> "RecensementCampagneBase":
        """A-8: date_debut must be <= date_fin when both are provided."""
        if self.date_debut is not None and self.date_fin is not None:
            if self.date_debut > self.date_fin:
                raise ValueError(
                    "La date de début doit être antérieure ou égale à la date de fin. "
                    "/ يجب أن يكون تاريخ البدء قبل أو يساوي تاريخ الانتهاء."
                )
        return self


class RecensementCampagneCreate(RecensementCampagneBase):
    # Status is always forced to 'preparation' — use /activate and /close endpoints to change status.
    statut: Literal["preparation"] = "preparation"


class RecensementCampagneUpdate(BaseModel):
    """Update schema — statut intentionally excluded; use /activate or /close endpoints."""
    nom_fr: Optional[str] = None
    nom_ar: Optional[str] = None
    date_debut: Optional[date] = None
    date_fin: Optional[date] = None
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None

    @field_validator("annee", mode="before", check_fields=False)
    @classmethod
    def validate_annee(cls, v: int) -> int:  # pragma: no cover
        if v is not None and not (2000 <= int(v) <= 2100):
            raise ValueError("L'année doit être comprise entre 2000 et 2100")
        return v

    @model_validator(mode="after")
    def validate_dates_coherence(self) -> "RecensementCampagneUpdate":
        """A-8: date_debut must be <= date_fin when both are provided."""
        if self.date_debut is not None and self.date_fin is not None:
            if self.date_debut > self.date_fin:
                raise ValueError(
                    "La date de début doit être antérieure ou égale à la date de fin. "
                    "/ يجب أن يكون تاريخ البدء قبل أو يساوي تاريخ الانتهاء."
                )
        return self


class RecensementCampagne(RecensementCampagneBase):
    id: int
    created_by_user_id: Optional[int] = None

    class Config:
        from_attributes = True


class RecensementCampagneStats(RecensementCampagne):
    """Campaign with statistics"""
    total_dossiers: int = 0
    dossiers_en_cours: int = 0
    dossiers_valides: int = 0
    taux_progression: float = 0.0


class CampagneTerritoryResponse(BaseModel):
    """A wilaya assigned to a campaign's territorial scope."""
    id: int
    campagne_id: int
    wilaya_id: int
    wilaya_nom_fr: Optional[str] = None
    wilaya_nom_ar: Optional[str] = None

    class Config:
        from_attributes = True


class CampagneTerritoryAdd(BaseModel):
    wilaya_id: int
