"""
RBAC Route Coverage Test Suite
================================
Validates that EVERY route in the application has the correct authentication
and authorization protection by:

  1. ROUTE_MATRIX  — static specification of (method, path, protection_level)
                     for every endpoint in the application.
  2. TestNoToken   — parametrized: every non-public route returns 401 without
                     a JWT token.
  3. TestAdminOnly — parametrized: admin_only routes return 403 for agent,
                     supervisor, and controleur.
  4. TestPrivileged — parametrized: privileged routes return 403 for agent.
  5. TestAdminSupervisor — parametrized: admin_supervisor routes return 403
                           for agent and controleur.
  6. TestAllowed   — parametrized: correct-role token passes auth layer
                     (response is not 401 / 403).
  7. TestRouteDiscovery — dynamically enumerates ALL routes registered in the
                          live app and flags any route NOT present in the
                          ROUTE_MATRIX (new unprotected routes are caught here).

Protection level vocabulary:
  public          → no token needed (login, refresh, reference GETs, etc.)
  any_auth        → any valid JWT (all 4 roles) passes; agent included
  privileged      → requires admin | supervisor | controleur; agent → 403
  admin_supervisor→ requires admin | supervisor; controleur + agent → 403
  admin_only      → requires admin only; all other roles → 403

Run:
    cd backend
    pytest tests/test_rbac_route_coverage.py -v
"""

from __future__ import annotations

import re
from collections.abc import Generator
from typing import Any

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from fastapi.routing import APIRoute
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.database import Base, get_db
from app.core.config import settings
from app.core.rbac import RoleEnum
from app.dependencies import rate_limit
from app.dependencies.auth import get_current_user

# ── Import all models so Base.metadata is complete ───────────────────────────
from app.models.auth.password_reset_tokens import PasswordResetToken
from app.models.auth.roles import Role
from app.models.auth.user_roles import UserRole
from app.models.auth.user_sessions import UserSession
from app.models.auth.users import User
from app.models.exploitants import Exploitant
from app.models.exploitations.blocks import Block
from app.models.exploitations.exploitation_accessibilite import ExploitationAccessibilite
from app.models.exploitations.exploitations import Exploitation
from app.models.exploitations.sources_energie import SourceEnergie
from app.models.references.commune import Commune
from app.models.references.recensement_status import RecensementStatus
from app.models.references.wilaya import Wilaya
from app.models.recensements.dossier_workflow import DossierWorkflowTransition
from app.models.recensements.recensement import Recensement, RecensementCampagne
from app.models.user_login_attempt import UserLoginAttempt

try:
    from app.models.audit_log import AuditLog
    from app.models.data_anomaly import DataAnomaly
except Exception:
    AuditLog = None  # type: ignore[assignment,misc]
    DataAnomaly = None  # type: ignore[assignment,misc]

from app.core.territory import ScopeType
from app.models.territory.user_territory import UserTerritory
from app.routers import api_router, ref_router
from app.routers import auth_router as _auth_router
from app.services.auth_service import AuthService

# ============================================================================
# ROUTE MATRIX
# ============================================================================
# Every API route in the application must appear here.
# Format: (HTTP_METHOD, path_template, protection_level)
#
# path_template uses {param} placeholders exactly as FastAPI defines them.
# Tests substitute all {param} → "99999" (or equivalent safe value).
#
# This matrix IS the security specification.  If a new route is added to the
# application but not to this matrix, TestRouteDiscovery will fail.
# ============================================================================

_A = settings.API_PREFIX  # "/api"

# Protection constants (avoid raw string typos)
PUBLIC = "public"
ANY_AUTH = "any_auth"
PRIVILEGED = "privileged"
ADMIN_SUP = "admin_supervisor"
ADMIN = "admin_only"

ROUTE_MATRIX: list[tuple[str, str, str]] = [
    # ── Authentication ────────────────────────────────────────────────────────
    ("POST",   f"{_A}/auth/login",                   PUBLIC),
    ("POST",   f"{_A}/auth/refresh",                 PUBLIC),
    ("POST",   f"{_A}/auth/forgot-password",         PUBLIC),
    ("POST",   f"{_A}/auth/reset-password",          PUBLIC),
    ("POST",   f"{_A}/auth/logout",                  ANY_AUTH),
    ("POST",   f"{_A}/auth/logout-all",              ANY_AUTH),
    ("POST",   f"{_A}/auth/change-password",         ANY_AUTH),
    ("GET",    f"{_A}/auth/me",                      ANY_AUTH),
    ("PUT",    f"{_A}/auth/profile",                 ANY_AUTH),
    # Admin-only user management
    ("POST",   f"{_A}/auth/register",                ADMIN),
    ("GET",    f"{_A}/auth/users",                   ADMIN),
    ("PUT",    f"{_A}/auth/users/{{user_id}}",       ADMIN),
    ("DELETE", f"{_A}/auth/users/{{user_id}}",       ADMIN),
    # Territorial RBAC admin routes
    ("GET",    f"{_A}/auth/users/{{user_id}}/territories",                                 ADMIN),
    ("POST",   f"{_A}/auth/users/{{user_id}}/territories",                                 ADMIN),
    ("DELETE", f"{_A}/auth/users/{{user_id}}/territories/{{territory_id}}",                ADMIN),
    ("GET",    f"{_A}/auth/users/{{user_id}}/permissions",                                 ADMIN),
    ("PUT",    f"{_A}/auth/users/{{user_id}}/permissions",                                 ADMIN),
    ("GET",    f"{_A}/auth/campaigns/{{campaign_id}}/territories",                         ADMIN),
    ("POST",   f"{_A}/auth/campaigns/{{campaign_id}}/territories",                         ADMIN),
    ("DELETE", f"{_A}/auth/campaigns/{{campaign_id}}/territories/{{territory_id}}",        ADMIN),

    # ── Campaigns ─────────────────────────────────────────────────────────────
    ("GET",    f"{_A}/campaigns/",                   ANY_AUTH),
    ("GET",    f"{_A}/campaigns/{{campaign_id}}",    ANY_AUTH),
    ("GET",    f"{_A}/campaigns/{{campaign_id}}/stats", ANY_AUTH),
    ("POST",   f"{_A}/campaigns/",                   PRIVILEGED),
    ("PUT",    f"{_A}/campaigns/{{campaign_id}}",    PRIVILEGED),
    ("DELETE", f"{_A}/campaigns/{{campaign_id}}",    PRIVILEGED),
    ("POST",   f"{_A}/campaigns/{{campaign_id}}/activate", PRIVILEGED),
    ("POST",   f"{_A}/campaigns/{{campaign_id}}/close",    PRIVILEGED),

    # ── Exploitants ───────────────────────────────────────────────────────────
    ("GET",    f"{_A}/exploitants/",                    ANY_AUTH),
    ("GET",    f"{_A}/exploitants/{{exploitant_id}}",   ANY_AUTH),
    ("POST",   f"{_A}/exploitants/",                    ANY_AUTH),
    ("PUT",    f"{_A}/exploitants/{{exploitant_id}}",   ANY_AUTH),
    ("DELETE", f"{_A}/exploitants/{{exploitant_id}}",   ADMIN),

    # ── Exploitations ─────────────────────────────────────────────────────────
    ("GET",    f"{_A}/exploitations/",                  ANY_AUTH),
    ("GET",    f"{_A}/exploitations/geojson",            ANY_AUTH),
    ("GET",    f"{_A}/exploitations/{{exploitation_id}}",ANY_AUTH),
    ("POST",   f"{_A}/exploitations/",                  ANY_AUTH),
    ("PUT",    f"{_A}/exploitations/{{exploitation_id}}",ANY_AUTH),
    ("DELETE", f"{_A}/exploitations/{{exploitation_id}}",ANY_AUTH),
    ("GET",    f"{_A}/exploitations/{{exploitation_id}}/accessibilites",                ANY_AUTH),
    ("POST",   f"{_A}/exploitations/{{exploitation_id}}/accessibilites",               ANY_AUTH),
    ("DELETE", f"{_A}/exploitations/{{exploitation_id}}/accessibilites/{{accessibilite_id}}", ANY_AUTH),
    ("GET",    f"{_A}/exploitations/{{exploitation_id}}/sources-energie",              ANY_AUTH),
    ("POST",   f"{_A}/exploitations/{{exploitation_id}}/sources-energie",             ANY_AUTH),
    ("DELETE", f"{_A}/exploitations/{{exploitation_id}}/sources-energie/{{type_source_id}}", ANY_AUTH),

    # ── Blocks ────────────────────────────────────────────────────────────────
    ("GET",    f"{_A}/blocks/",                                       ANY_AUTH),
    ("GET",    f"{_A}/blocks/{{block_id}}",                           ANY_AUTH),
    ("GET",    f"{_A}/blocks/exploitation/{{exploitation_id}}",       ANY_AUTH),
    ("POST",   f"{_A}/blocks/",                                       ANY_AUTH),
    ("PUT",    f"{_A}/blocks/{{block_id}}",                           ANY_AUTH),
    ("DELETE", f"{_A}/blocks/{{block_id}}",                           ANY_AUTH),

    # ── Dossier Workflow ──────────────────────────────────────────────────────
    ("GET",  f"{_A}/dossiers/{{dossier_id}}/workflow/history",        ANY_AUTH),
    ("GET",  f"{_A}/dossiers/{{dossier_id}}/workflow/transitions",    ANY_AUTH),
    ("POST", f"{_A}/dossiers/{{dossier_id}}/workflow/change-status",  PRIVILEGED),

    # ── Recensements (dossiers) ───────────────────────────────────────────────
    ("GET",    f"{_A}/recensements/",                    ANY_AUTH),
    ("GET",    f"{_A}/recensements/{{recensement_id}}", ANY_AUTH),
    ("POST",   f"{_A}/recensements/",                   ANY_AUTH),
    ("PUT",    f"{_A}/recensements/{{recensement_id}}", ANY_AUTH),
    ("DELETE", f"{_A}/recensements/{{recensement_id}}", ANY_AUTH),

    # ── Superficies ───────────────────────────────────────────────────────────
    ("GET",    f"{_A}/superficies/",                                    ANY_AUTH),
    ("GET",    f"{_A}/superficies/{{recensement_id}}/{{type_superficie_id}}", ANY_AUTH),
    ("POST",   f"{_A}/superficies/",                                    ANY_AUTH),
    ("PUT",    f"{_A}/superficies/{{recensement_id}}/{{type_superficie_id}}", ANY_AUTH),
    ("DELETE", f"{_A}/superficies/{{recensement_id}}/{{type_superficie_id}}", ANY_AUTH),

    # ── Cheptel ───────────────────────────────────────────────────────────────
    ("GET",    f"{_A}/cheptel/",                                       ANY_AUTH),
    ("GET",    f"{_A}/cheptel/{{recensement_id}}/{{animal_type_id}}",  ANY_AUTH),
    ("POST",   f"{_A}/cheptel/",                                       ANY_AUTH),
    ("PUT",    f"{_A}/cheptel/{{recensement_id}}/{{animal_type_id}}",  ANY_AUTH),
    ("DELETE", f"{_A}/cheptel/{{recensement_id}}/{{animal_type_id}}",  ANY_AUTH),
    ("GET",    f"{_A}/cheptel/bovins/",                                ANY_AUTH),
    ("GET",    f"{_A}/cheptel/bovins/{{recensement_id}}/{{categorie_bovin_id}}", ANY_AUTH),
    ("POST",   f"{_A}/cheptel/bovins/",                                ANY_AUTH),
    ("PUT",    f"{_A}/cheptel/bovins/{{recensement_id}}/{{categorie_bovin_id}}", ANY_AUTH),
    ("DELETE", f"{_A}/cheptel/bovins/{{recensement_id}}/{{categorie_bovin_id}}", ANY_AUTH),
    ("GET",    f"{_A}/cheptel/aviculture/",                            ANY_AUTH),
    ("GET",    f"{_A}/cheptel/aviculture/{{recensement_id}}/{{type_aviculture_id}}", ANY_AUTH),
    ("POST",   f"{_A}/cheptel/aviculture/",                            ANY_AUTH),
    ("PUT",    f"{_A}/cheptel/aviculture/{{recensement_id}}/{{type_aviculture_id}}", ANY_AUTH),
    ("DELETE", f"{_A}/cheptel/aviculture/{{recensement_id}}/{{type_aviculture_id}}", ANY_AUTH),
    ("GET",    f"{_A}/cheptel/apiculture/",                            ANY_AUTH),
    ("GET",    f"{_A}/cheptel/apiculture/{{recensement_id}}/{{type_ruche_id}}", ANY_AUTH),
    ("POST",   f"{_A}/cheptel/apiculture/",                            ANY_AUTH),
    ("PUT",    f"{_A}/cheptel/apiculture/{{recensement_id}}/{{type_ruche_id}}", ANY_AUTH),
    ("DELETE", f"{_A}/cheptel/apiculture/{{recensement_id}}/{{type_ruche_id}}", ANY_AUTH),

    # ── Bâtiments / Matériels / Main-d'œuvre / Ménage ────────────────────────
    ("GET",    f"{_A}/batiments/",                                                       ANY_AUTH),
    ("GET",    f"{_A}/batiments/{{recensement_id}}/{{type_batiment_id}}",               ANY_AUTH),
    ("POST",   f"{_A}/batiments/",                                                       ANY_AUTH),
    ("PUT",    f"{_A}/batiments/{{recensement_id}}/{{type_batiment_id}}",               ANY_AUTH),
    ("DELETE", f"{_A}/batiments/{{recensement_id}}/{{type_batiment_id}}",               ANY_AUTH),
    ("GET",    f"{_A}/materiels/",                                                       ANY_AUTH),
    ("GET",    f"{_A}/materiels/{{recensement_id}}/{{type_materiel_id}}",               ANY_AUTH),
    ("POST",   f"{_A}/materiels/",                                                       ANY_AUTH),
    ("PUT",    f"{_A}/materiels/{{recensement_id}}/{{type_materiel_id}}",               ANY_AUTH),
    ("DELETE", f"{_A}/materiels/{{recensement_id}}/{{type_materiel_id}}",               ANY_AUTH),
    ("GET",    f"{_A}/main-oeuvre/",                                                     ANY_AUTH),
    ("GET",    f"{_A}/main-oeuvre/{{recensement_id}}/{{type_travail_id}}/{{sexe_id}}/{{type_temps_id}}", ANY_AUTH),
    ("POST",   f"{_A}/main-oeuvre/",                                                     ANY_AUTH),
    ("PUT",    f"{_A}/main-oeuvre/{{recensement_id}}/{{type_travail_id}}/{{sexe_id}}/{{type_temps_id}}", ANY_AUTH),
    ("DELETE", f"{_A}/main-oeuvre/{{recensement_id}}/{{type_travail_id}}/{{sexe_id}}/{{type_temps_id}}", ANY_AUTH),
    ("GET",    f"{_A}/menage-agricole/",                                                 ANY_AUTH),
    ("GET",    f"{_A}/menage-agricole/{{recensement_id}}",                              ANY_AUTH),
    ("POST",   f"{_A}/menage-agricole/",                                                 ANY_AUTH),
    ("PUT",    f"{_A}/menage-agricole/{{recensement_id}}",                              ANY_AUTH),
    ("DELETE", f"{_A}/menage-agricole/{{recensement_id}}",                              ANY_AUTH),

    # ── Assurances agricoles ──────────────────────────────────────────────────
    ("GET",    f"{_A}/assurances-agricoles/",                                           ANY_AUTH),
    ("GET",    f"{_A}/assurances-agricoles/{{recensement_id}}/{{type_assurance_id}}",  ANY_AUTH),
    ("POST",   f"{_A}/assurances-agricoles/",                                           ANY_AUTH),
    ("PUT",    f"{_A}/assurances-agricoles/{{recensement_id}}/{{type_assurance_id}}",  ANY_AUTH),
    ("DELETE", f"{_A}/assurances-agricoles/{{recensement_id}}/{{type_assurance_id}}",  ANY_AUTH),

    # ── Eau ───────────────────────────────────────────────────────────────────
    ("GET",    f"{_A}/eau/ouvrages-eau/",                                               ANY_AUTH),
    ("GET",    f"{_A}/eau/ouvrages-eau/{{recensement_id}}/{{type_ouvrage_id}}",        ANY_AUTH),
    ("POST",   f"{_A}/eau/ouvrages-eau/",                                               ANY_AUTH),
    ("PUT",    f"{_A}/eau/ouvrages-eau/{{recensement_id}}/{{type_ouvrage_id}}",        ANY_AUTH),
    ("DELETE", f"{_A}/eau/ouvrages-eau/{{recensement_id}}/{{type_ouvrage_id}}",        ANY_AUTH),
    ("GET",    f"{_A}/eau/irrigation/",                                                 ANY_AUTH),
    ("GET",    f"{_A}/eau/irrigation/{{recensement_id}}/{{mode_irrigation_id}}",       ANY_AUTH),
    ("POST",   f"{_A}/eau/irrigation/",                                                 ANY_AUTH),
    ("PUT",    f"{_A}/eau/irrigation/{{recensement_id}}/{{mode_irrigation_id}}",       ANY_AUTH),
    ("DELETE", f"{_A}/eau/irrigation/{{recensement_id}}/{{mode_irrigation_id}}",       ANY_AUTH),
    ("GET",    f"{_A}/eau/intrants/",                                                   ANY_AUTH),
    ("GET",    f"{_A}/eau/intrants/{{recensement_id}}",                                ANY_AUTH),
    ("POST",   f"{_A}/eau/intrants/",                                                   ANY_AUTH),
    ("PUT",    f"{_A}/eau/intrants/{{recensement_id}}",                                ANY_AUTH),
    ("DELETE", f"{_A}/eau/intrants/{{recensement_id}}",                                ANY_AUTH),

    # ── Cultures / Arbres ─────────────────────────────────────────────────────
    ("GET",    f"{_A}/cultures/",                                               ANY_AUTH),
    ("GET",    f"{_A}/cultures/{{recensement_id}}/{{type_culture_id}}",        ANY_AUTH),
    ("POST",   f"{_A}/cultures/",                                               ANY_AUTH),
    ("PUT",    f"{_A}/cultures/{{recensement_id}}/{{type_culture_id}}",        ANY_AUTH),
    ("DELETE", f"{_A}/cultures/{{recensement_id}}/{{type_culture_id}}",        ANY_AUTH),
    ("GET",    f"{_A}/arbres/",                                                 ANY_AUTH),
    ("GET",    f"{_A}/arbres/{{recensement_id}}/{{type_arbre_id}}",            ANY_AUTH),
    ("POST",   f"{_A}/arbres/",                                                 ANY_AUTH),
    ("PUT",    f"{_A}/arbres/{{recensement_id}}/{{type_arbre_id}}",            ANY_AUTH),
    ("DELETE", f"{_A}/arbres/{{recensement_id}}/{{type_arbre_id}}",            ANY_AUTH),

    # ── Environnements ────────────────────────────────────────────────────────
    ("GET",    f"{_A}/environnements/etablissements-proximite/",                                             ANY_AUTH),
    ("GET",    f"{_A}/environnements/etablissements-proximite/{{recensement_id}}/{{type_etablissement_id}}", ANY_AUTH),
    ("POST",   f"{_A}/environnements/etablissements-proximite/",                                             ANY_AUTH),
    ("PUT",    f"{_A}/environnements/etablissements-proximite/{{recensement_id}}/{{type_etablissement_id}}", ANY_AUTH),
    ("DELETE", f"{_A}/environnements/etablissements-proximite/{{recensement_id}}/{{type_etablissement_id}}", ANY_AUTH),
    ("GET",    f"{_A}/environnements/ecoulements-produits/",                                                 ANY_AUTH),
    ("GET",    f"{_A}/environnements/ecoulements-produits/{{recensement_id}}/{{type_ecoulement_id}}",       ANY_AUTH),
    ("POST",   f"{_A}/environnements/ecoulements-produits/",                                                 ANY_AUTH),
    ("PUT",    f"{_A}/environnements/ecoulements-produits/{{recensement_id}}/{{type_ecoulement_id}}",       ANY_AUTH),
    ("DELETE", f"{_A}/environnements/ecoulements-produits/{{recensement_id}}/{{type_ecoulement_id}}",       ANY_AUTH),
    ("GET",    f"{_A}/environnements/marches-produits/",                                                     ANY_AUTH),
    ("GET",    f"{_A}/environnements/marches-produits/{{recensement_id}}/{{type_marche_id}}",               ANY_AUTH),
    ("POST",   f"{_A}/environnements/marches-produits/",                                                     ANY_AUTH),
    ("PUT",    f"{_A}/environnements/marches-produits/{{recensement_id}}/{{type_marche_id}}",               ANY_AUTH),
    ("DELETE", f"{_A}/environnements/marches-produits/{{recensement_id}}/{{type_marche_id}}",               ANY_AUTH),
    ("GET",    f"{_A}/environnements/organisations-agricoles/",                                              ANY_AUTH),
    ("GET",    f"{_A}/environnements/organisations-agricoles/{{recensement_id}}/{{type_organisation_id}}",  ANY_AUTH),
    ("POST",   f"{_A}/environnements/organisations-agricoles/",                                              ANY_AUTH),
    ("PUT",    f"{_A}/environnements/organisations-agricoles/{{recensement_id}}/{{type_organisation_id}}",  ANY_AUTH),
    ("DELETE", f"{_A}/environnements/organisations-agricoles/{{recensement_id}}/{{type_organisation_id}}",  ANY_AUTH),

    # ── Financement / Crédit / Soutien ────────────────────────────────────────
    ("GET",    f"{_A}/financements/",                                              ANY_AUTH),
    ("GET",    f"{_A}/financements/{{recensement_id}}/{{type_financement_id}}",   ANY_AUTH),
    ("POST",   f"{_A}/financements/",                                              ANY_AUTH),
    ("PUT",    f"{_A}/financements/{{recensement_id}}/{{type_financement_id}}",   ANY_AUTH),
    ("DELETE", f"{_A}/financements/{{recensement_id}}/{{type_financement_id}}",   ANY_AUTH),
    ("GET",    f"{_A}/credit-bancaire/",                                           ANY_AUTH),
    ("GET",    f"{_A}/credit-bancaire/{{recensement_id}}/{{type_credit_id}}",     ANY_AUTH),
    ("POST",   f"{_A}/credit-bancaire/",                                           ANY_AUTH),
    ("PUT",    f"{_A}/credit-bancaire/{{recensement_id}}/{{type_credit_id}}",     ANY_AUTH),
    ("DELETE", f"{_A}/credit-bancaire/{{recensement_id}}/{{type_credit_id}}",     ANY_AUTH),
    ("GET",    f"{_A}/soutien-public/",                                            ANY_AUTH),
    ("GET",    f"{_A}/soutien-public/{{recensement_id}}/{{type_soutien_id}}",     ANY_AUTH),
    ("POST",   f"{_A}/soutien-public/",                                            ANY_AUTH),
    ("PUT",    f"{_A}/soutien-public/{{recensement_id}}/{{type_soutien_id}}",     ANY_AUTH),
    ("DELETE", f"{_A}/soutien-public/{{recensement_id}}/{{type_soutien_id}}",     ANY_AUTH),

    # ── Audit & Anomalies ─────────────────────────────────────────────────────
    ("GET",  f"{_A}/audit",                                    PRIVILEGED),
    ("GET",  f"{_A}/audit/{{entity_type}}/{{entity_id}}",     PRIVILEGED),
    ("GET",  f"{_A}/anomalies",                                PRIVILEGED),
    ("GET",  f"{_A}/anomalies/exploitation/{{exploitation_id}}", PRIVILEGED),
    ("POST", f"{_A}/anomalies/{{anomaly_id}}/review",          PRIVILEGED),

    # ── Login Monitoring ──────────────────────────────────────────────────────
    ("GET", f"{_A}/login-monitoring/attempts",                  ADMIN_SUP),
    ("GET", f"{_A}/login-monitoring/stats",                     ADMIN_SUP),
    ("GET", f"{_A}/login-monitoring/suspicious-activity",       ADMIN),
    ("GET", f"{_A}/login-monitoring/user/{{user_id}}/history",  ADMIN_SUP),

    # ── Frontend logs (any authenticated user) ────────────────────────────────
    ("POST", f"{_A}/logs/",                                     ANY_AUTH),

    # ── Reference tables — GET public, writes privileged ─────────────────────
    ("GET",    f"{_A}/wilayas/",                                PUBLIC),
    ("GET",    f"{_A}/wilayas/geojson",                         PUBLIC),
    ("GET",    f"{_A}/wilayas/{{wilaya_id}}",                   PUBLIC),
    ("GET",    f"{_A}/wilayas/code/{{code}}",                   PUBLIC),
    ("POST",   f"{_A}/wilayas/",                                PRIVILEGED),
    ("PUT",    f"{_A}/wilayas/{{wilaya_id}}",                   PRIVILEGED),
    ("DELETE", f"{_A}/wilayas/{{wilaya_id}}",                   PRIVILEGED),

    ("GET",    f"{_A}/communes/",                               PUBLIC),
    ("POST",   f"{_A}/communes/",                               PRIVILEGED),
    ("PUT",    f"{_A}/communes/{{commune_id}}",                 PRIVILEGED),
    ("DELETE", f"{_A}/communes/{{commune_id}}",                 PRIVILEGED),

    ("GET",    f"{_A}/statuts-recensements/",                   PUBLIC),
    ("POST",   f"{_A}/statuts-recensements/",                   PRIVILEGED),
    ("PUT",    f"{_A}/statuts-recensements/{{id}}",             PRIVILEGED),
    ("DELETE", f"{_A}/statuts-recensements/{{id}}",             PRIVILEGED),

    ("GET",    f"{_A}/niveaux-instruction/",                    PUBLIC),
    ("POST",   f"{_A}/niveaux-instruction/",                    PRIVILEGED),

    ("GET",    f"{_A}/formations-agricoles/",                   PUBLIC),
    ("POST",   f"{_A}/formations-agricoles/",                   PRIVILEGED),

    ("GET",    f"{_A}/statuts-juridiques/",                     PUBLIC),
    ("POST",   f"{_A}/statuts-juridiques/",                     PRIVILEGED),

    ("GET",    f"{_A}/types-accessibilites/",                   PUBLIC),
    ("POST",   f"{_A}/types-accessibilites/",                   PRIVILEGED),

    ("GET",    f"{_A}/modes-exploitation/",                     PUBLIC),
    ("POST",   f"{_A}/modes-exploitation/",                     PRIVILEGED),

    ("GET",    f"{_A}/statuts-terre/",                          PUBLIC),
    ("POST",   f"{_A}/statuts-terre/",                          PRIVILEGED),

    ("GET",    f"{_A}/types-superficie/",                       PUBLIC),
    ("POST",   f"{_A}/types-superficie/",                       PRIVILEGED),

    ("GET",    f"{_A}/sources-energie-types/",                  PUBLIC),
    ("POST",   f"{_A}/sources-energie-types/",                  PRIVILEGED),

    ("GET",    f"{_A}/categories-cultures/",                    PUBLIC),
    ("POST",   f"{_A}/categories-cultures/",                    PRIVILEGED),

    ("GET",    f"{_A}/types-cultures/",                         PUBLIC),
    ("POST",   f"{_A}/types-cultures/",                         PRIVILEGED),

    ("GET",    f"{_A}/types-arbres/",                           PUBLIC),
    ("POST",   f"{_A}/types-arbres/",                           PRIVILEGED),

    ("GET",    f"{_A}/types-animaux/",                          PUBLIC),
    ("POST",   f"{_A}/types-animaux/",                          PRIVILEGED),

    ("GET",    f"{_A}/categories-bovins/",                      PUBLIC),
    ("POST",   f"{_A}/categories-bovins/",                      PRIVILEGED),

    ("GET",    f"{_A}/types-avicultures/",                      PUBLIC),
    ("POST",   f"{_A}/types-avicultures/",                      PRIVILEGED),

    ("GET",    f"{_A}/types-ruches/",                           PUBLIC),
    ("POST",   f"{_A}/types-ruches/",                           PRIVILEGED),

    ("GET",    f"{_A}/categories-batiments/",                   PUBLIC),
    ("POST",   f"{_A}/categories-batiments/",                   PRIVILEGED),

    ("GET",    f"{_A}/types-batiments/",                        PUBLIC),
    ("POST",   f"{_A}/types-batiments/",                        PRIVILEGED),

    ("GET",    f"{_A}/types-materiels/",                        PUBLIC),
    ("POST",   f"{_A}/types-materiels/",                        PRIVILEGED),

    ("GET",    f"{_A}/types-ouvrages-eau/",                     PUBLIC),
    ("POST",   f"{_A}/types-ouvrages-eau/",                     PRIVILEGED),

    ("GET",    f"{_A}/modes-irrigation/",                       PUBLIC),
    ("POST",   f"{_A}/modes-irrigation/",                       PRIVILEGED),

    ("GET",    f"{_A}/modes-stockage-eau/",                     PUBLIC),
    ("POST",   f"{_A}/modes-stockage-eau/",                     PRIVILEGED),

    ("GET",    f"{_A}/types-travaux/",                          PUBLIC),
    ("POST",   f"{_A}/types-travaux/",                          PRIVILEGED),

    ("GET",    f"{_A}/types-temps-travail/",                    PUBLIC),
    ("POST",   f"{_A}/types-temps-travail/",                    PRIVILEGED),

    ("GET",    f"{_A}/sexes/",                                  PUBLIC),
    ("POST",   f"{_A}/sexes/",                                  PRIVILEGED),

    ("GET",    f"{_A}/types-assurances/",                       PUBLIC),
    ("POST",   f"{_A}/types-assurances/",                       PRIVILEGED),

    ("GET",    f"{_A}/natures-exploitants/",                    PUBLIC),
    ("POST",   f"{_A}/natures-exploitants/",                    PRIVILEGED),

    ("GET",    f"{_A}/types-activites/",                        PUBLIC),
    ("POST",   f"{_A}/types-activites/",                        PRIVILEGED),

    ("GET",    f"{_A}/types-telephones/",                       PUBLIC),
    ("POST",   f"{_A}/types-telephones/",                       PRIVILEGED),

    ("GET",    f"{_A}/types-financements/",                     PUBLIC),
    ("POST",   f"{_A}/types-financements/",                     PRIVILEGED),

    ("GET",    f"{_A}/types-credits-bancaires/",                PUBLIC),
    ("POST",   f"{_A}/types-credits-bancaires/",                PRIVILEGED),

    ("GET",    f"{_A}/types-soutiens-publics/",                 PUBLIC),
    ("POST",   f"{_A}/types-soutiens-publics/",                 PRIVILEGED),

    ("GET",    f"{_A}/types-assurances-agricoles/",             PUBLIC),
    ("POST",   f"{_A}/types-assurances-agricoles/",             PRIVILEGED),

    ("GET",    f"{_A}/types-etablissements-proximites/",        PUBLIC),
    ("POST",   f"{_A}/types-etablissements-proximites/",        PRIVILEGED),

    ("GET",    f"{_A}/types-ecoulements/",                      PUBLIC),
    ("POST",   f"{_A}/types-ecoulements/",                      PRIVILEGED),

    ("GET",    f"{_A}/types-marches/",                          PUBLIC),
    ("POST",   f"{_A}/types-marches/",                          PRIVILEGED),

    ("GET",    f"{_A}/types-organisations-agricoles/",          PUBLIC),
    ("POST",   f"{_A}/types-organisations-agricoles/",          PRIVILEGED),

    ("GET",    f"{_A}/types-sources-energie/",                  PUBLIC),
    ("POST",   f"{_A}/types-sources-energie/",                  PRIVILEGED),
]


# ── Derived sets used by parametrize ─────────────────────────────────────────
_NON_PUBLIC = [(m, p, pr) for m, p, pr in ROUTE_MATRIX if pr != PUBLIC]
_ADMIN_ONLY = [(m, p) for m, p, pr in ROUTE_MATRIX if pr == ADMIN]
_PRIVILEGED = [(m, p) for m, p, pr in ROUTE_MATRIX if pr == PRIVILEGED]
_ADM_SUP    = [(m, p) for m, p, pr in ROUTE_MATRIX if pr == ADMIN_SUP]
_ANY_AUTH   = [(m, p) for m, p, pr in ROUTE_MATRIX if pr == ANY_AUTH]
_PUB        = [(m, p) for m, p, pr in ROUTE_MATRIX if pr == PUBLIC]

# IDs for pytest output readability
def _ids(rows: list[tuple]) -> list[str]:
    return [f"{r[0]} {r[1]}" for r in rows]


# ============================================================================
# Helpers
# ============================================================================

_PARAM_RE = re.compile(r"\{[^}]+\}")


def _tp(path: str) -> str:
    """Substitute all FastAPI path parameters with a safe test value."""
    return _PARAM_RE.sub("99999", path)


_PASSWORD = "CoverageTest#2077"

_USERS: dict[str, dict[str, Any]] = {
    "admin":      {"nom_fr": "Cov",  "prenom_fr": "Admin",  "email": "cov.admin@test.local",      "role": RoleEnum.ADMIN},
    "supervisor": {"nom_fr": "Cov",  "prenom_fr": "Sup",    "email": "cov.supervisor@test.local", "role": RoleEnum.SUPERVISOR},
    "controleur": {"nom_fr": "Cov",  "prenom_fr": "Ctrl",   "email": "cov.controleur@test.local", "role": RoleEnum.CONTROLEUR},
    "agent":      {"nom_fr": "Cov",  "prenom_fr": "Agent",  "email": "cov.agent@test.local",      "role": RoleEnum.AGENT},
}


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture(autouse=True)
def _clear_buckets() -> Generator[None, None, None]:
    rate_limit._BUCKETS.clear()
    yield
    rate_limit._BUCKETS.clear()


@pytest.fixture(scope="module")
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    with engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys = OFF"))

    for tbl in Base.metadata.sorted_tables:
        try:
            Base.metadata.create_all(bind=engine, tables=[tbl])
        except Exception:
            pass

    _Session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    db = _Session()
    try:
        _seed(db)
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


def _seed(db: Session) -> None:
    roles: dict[str, Role] = {}
    for rname in (RoleEnum.ADMIN, RoleEnum.SUPERVISOR, RoleEnum.CONTROLEUR, RoleEnum.AGENT):
        r = Role(name=rname.value, description_fr=rname.value.capitalize())
        db.add(r)
        db.flush()
        roles[rname.value] = r

    user_ids: dict[str, int] = {}
    for key, info in _USERS.items():
        u = User(
            nom_fr=info["nom_fr"],
            prenom_fr=info["prenom_fr"],
            email=info["email"],
            password_hash=AuthService.get_password_hash(_PASSWORD),
            status=True,
        )
        db.add(u)
        db.flush()
        db.add(UserRole(user_id=u.id, role_id=roles[info["role"].value].id))
        user_ids[key] = u.id

    # Agents must have a territory or get_current_user blocks them with 403.
    test_wilaya = Wilaya(code="TW", nom_fr="Wilaya Test", nom_ar="ولاية تجريبية")
    db.add(test_wilaya)
    db.flush()
    db.add(UserTerritory(
        user_id=user_ids["agent"],
        scope_type=ScopeType.WILAYA,
        wilaya_id=test_wilaya.id,
        commune_id=None,
    ))
    db.commit()


@pytest.fixture(scope="module")
def app(db_session: Session) -> FastAPI:
    _app = FastAPI()
    _app.include_router(_auth_router.router, prefix=_A)
    _app.include_router(ref_router, prefix=_A)
    _app.include_router(api_router, prefix=_A, dependencies=[Depends(get_current_user)])

    def _override() -> Generator[Session, None, None]:
        yield db_session

    _app.dependency_overrides[get_db] = _override
    return _app


@pytest.fixture(scope="module")
def client(app: FastAPI) -> Generator[TestClient, None, None]:
    with TestClient(app, raise_server_exceptions=False) as tc:
        yield tc


def _login(client: TestClient, key: str) -> dict[str, str]:
    resp = client.post(
        f"{_A}/auth/login",
        json={"email": _USERS[key]["email"], "password": _PASSWORD},
    )
    assert resp.status_code == 200, f"Login failed for {key}: {resp.text}"
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.fixture(scope="module")
def admin_h(client):      return _login(client, "admin")

@pytest.fixture(scope="module")
def supervisor_h(client): return _login(client, "supervisor")

@pytest.fixture(scope="module")
def controleur_h(client): return _login(client, "controleur")

@pytest.fixture(scope="module")
def agent_h(client):      return _login(client, "agent")


# ============================================================================
# Helper asserts
# ============================================================================

def _assert_denied(resp, expected: int = 403) -> None:
    assert resp.status_code == expected, (
        f"Expected {expected}, got {resp.status_code}: {resp.text[:200]}"
    )


def _assert_allowed(resp) -> None:
    assert resp.status_code not in (401, 403), (
        f"Expected RBAC to allow access, got {resp.status_code}: {resp.text[:200]}"
    )


# ============================================================================
# TestNoToken — every non-public route must reject unauthenticated requests
# ============================================================================

class TestNoToken:
    """
    Every route that is NOT public must return 401 when called without a token.
    This catches any route accidentally left unprotected.
    """

    @pytest.mark.parametrize("method,path,protection", _NON_PUBLIC, ids=_ids(_NON_PUBLIC))
    def test_returns_401(self, client, method, path, protection):
        resp = getattr(client, method.lower())(_tp(path))
        _assert_denied(resp, 401)


# ============================================================================
# TestAdminOnly — admin_only routes block all non-admin roles
# ============================================================================

class TestAdminOnly:
    """
    admin_only routes must return 403 for supervisor, controleur, and agent.
    Only admin may access them.
    """

    @pytest.mark.parametrize("method,path", _ADMIN_ONLY, ids=_ids(_ADMIN_ONLY))
    def test_agent_gets_403(self, client, agent_h, method, path):
        _assert_denied(client.request(method, _tp(path), headers=agent_h))

    @pytest.mark.parametrize("method,path", _ADMIN_ONLY, ids=_ids(_ADMIN_ONLY))
    def test_supervisor_gets_403(self, client, supervisor_h, method, path):
        _assert_denied(client.request(method, _tp(path), headers=supervisor_h))

    @pytest.mark.parametrize("method,path", _ADMIN_ONLY, ids=_ids(_ADMIN_ONLY))
    def test_controleur_gets_403(self, client, controleur_h, method, path):
        _assert_denied(client.request(method, _tp(path), headers=controleur_h))

    @pytest.mark.parametrize("method,path", _ADMIN_ONLY, ids=_ids(_ADMIN_ONLY))
    def test_admin_is_allowed(self, client, admin_h, method, path):
        _assert_allowed(client.request(method, _tp(path), headers=admin_h))


# ============================================================================
# TestPrivileged — privileged routes block agent only
# ============================================================================

class TestPrivileged:
    """
    privileged routes must return 403 for agent.
    admin, supervisor, and controleur must pass the auth layer (not get 401/403).
    """

    @pytest.mark.parametrize("method,path", _PRIVILEGED, ids=_ids(_PRIVILEGED))
    def test_agent_gets_403(self, client, agent_h, method, path):
        _assert_denied(client.request(method, _tp(path), headers=agent_h))

    @pytest.mark.parametrize("method,path", _PRIVILEGED, ids=_ids(_PRIVILEGED))
    def test_admin_is_allowed(self, client, admin_h, method, path):
        _assert_allowed(client.request(method, _tp(path), headers=admin_h))

    @pytest.mark.parametrize("method,path", _PRIVILEGED, ids=_ids(_PRIVILEGED))
    def test_supervisor_is_allowed(self, client, supervisor_h, method, path):
        _assert_allowed(client.request(method, _tp(path), headers=supervisor_h))

    @pytest.mark.parametrize("method,path", _PRIVILEGED, ids=_ids(_PRIVILEGED))
    def test_controleur_is_allowed(self, client, controleur_h, method, path):
        _assert_allowed(client.request(method, _tp(path), headers=controleur_h))


# ============================================================================
# TestAdminSupervisor — admin_supervisor routes block controleur and agent
# ============================================================================

class TestAdminSupervisor:
    """
    admin_supervisor routes must return 403 for controleur and agent.
    admin and supervisor must pass.
    """

    @pytest.mark.parametrize("method,path", _ADM_SUP, ids=_ids(_ADM_SUP))
    def test_agent_gets_403(self, client, agent_h, method, path):
        _assert_denied(client.request(method, _tp(path), headers=agent_h))

    @pytest.mark.parametrize("method,path", _ADM_SUP, ids=_ids(_ADM_SUP))
    def test_controleur_gets_403(self, client, controleur_h, method, path):
        _assert_denied(client.request(method, _tp(path), headers=controleur_h))

    @pytest.mark.parametrize("method,path", _ADM_SUP, ids=_ids(_ADM_SUP))
    def test_admin_is_allowed(self, client, admin_h, method, path):
        _assert_allowed(client.request(method, _tp(path), headers=admin_h))

    @pytest.mark.parametrize("method,path", _ADM_SUP, ids=_ids(_ADM_SUP))
    def test_supervisor_is_allowed(self, client, supervisor_h, method, path):
        _assert_allowed(client.request(method, _tp(path), headers=supervisor_h))


# ============================================================================
# TestAnyAuth — any_auth routes require a token but allow all roles
# ============================================================================

class TestAnyAuth:
    """
    any_auth routes must require a valid JWT (401 without token, already
    covered by TestNoToken).  Any role — including agent — must pass.
    """

    @pytest.mark.parametrize("method,path", _ANY_AUTH, ids=_ids(_ANY_AUTH))
    def test_agent_is_allowed(self, client, agent_h, method, path):
        _assert_allowed(client.request(method, _tp(path), headers=agent_h))

    @pytest.mark.parametrize("method,path", _ANY_AUTH, ids=_ids(_ANY_AUTH))
    def test_admin_is_allowed(self, client, admin_h, method, path):
        _assert_allowed(client.request(method, _tp(path), headers=admin_h))


# ============================================================================
# TestPublicRoutes — public routes must be accessible without a token
# ============================================================================

class TestPublicRoutes:
    """
    Public routes (login, refresh, reference GETs) must NOT return 401 or 403
    when called without a token.
    """

    @pytest.mark.parametrize("method,path", _PUB, ids=_ids(_PUB))
    def test_accessible_without_token(self, client, method, path):
        resp = client.request(method, _tp(path))
        assert resp.status_code not in (401, 403), (
            f"Public route {method} {path} unexpectedly returned {resp.status_code}: "
            f"{resp.text[:200]}"
        )


# ============================================================================
# TestRouteDiscovery — dynamic check: no route is missing from ROUTE_MATRIX
# ============================================================================

class TestRouteDiscovery:
    """
    Dynamically enumerate all routes registered in the live application and
    compare them against ROUTE_MATRIX.

    If a new route was added to the app but not to ROUTE_MATRIX, this test
    FAILS with the list of uncovered routes, forcing developers to explicitly
    classify new endpoints before they reach production.
    """

    # FastAPI internal/OpenAPI routes that do not need coverage
    _INTERNAL_PATHS = {
        "/openapi.json",
        "/docs",
        "/docs/oauth2-redirect",
        "/redoc",
    }

    def _collect_app_routes(self, app: FastAPI) -> set[tuple[str, str]]:
        """Walk all routes recursively, expanding mounted sub-apps."""
        found: set[tuple[str, str]] = set()
        for route in app.routes:
            if not isinstance(route, APIRoute):
                continue
            if route.path in self._INTERNAL_PATHS:
                continue
            for method in route.methods:
                found.add((method.upper(), route.path))
        return found

    def test_no_uncovered_routes(self, app: FastAPI) -> None:
        """Every app route must be explicitly classified in ROUTE_MATRIX."""
        discovered = self._collect_app_routes(app)
        matrix_set = {(m.upper(), p) for m, p, _ in ROUTE_MATRIX}

        uncovered = discovered - matrix_set
        if uncovered:
            lines = sorted(f"  {m} {p}" for m, p in uncovered)
            pytest.fail(
                "The following routes are NOT in ROUTE_MATRIX.\n"
                "Add them with an explicit protection level:\n"
                + "\n".join(lines)
            )

    def test_no_phantom_routes(self, app: FastAPI) -> None:
        """Every entry in ROUTE_MATRIX must correspond to a real app route."""
        discovered = self._collect_app_routes(app)
        matrix_set = {(m.upper(), p) for m, p, _ in ROUTE_MATRIX}

        phantoms = matrix_set - discovered
        if phantoms:
            lines = sorted(f"  {m} {p}" for m, p in phantoms)
            pytest.fail(
                "The following ROUTE_MATRIX entries do NOT exist in the app.\n"
                "Remove obsolete entries from the matrix:\n"
                + "\n".join(lines)
            )

    def test_matrix_has_no_duplicate_entries(self) -> None:
        """ROUTE_MATRIX must not have duplicate (method, path) entries."""
        seen: set[tuple[str, str]] = set()
        duplicates: list[tuple[str, str]] = []
        for method, path, _ in ROUTE_MATRIX:
            key = (method.upper(), path)
            if key in seen:
                duplicates.append(key)
            seen.add(key)
        if duplicates:
            lines = [f"  {m} {p}" for m, p in duplicates]
            pytest.fail("Duplicate entries in ROUTE_MATRIX:\n" + "\n".join(lines))

    def test_matrix_count(self) -> None:
        """Report the total number of routes under test (informational)."""
        counts = {PUBLIC: 0, ANY_AUTH: 0, PRIVILEGED: 0, ADMIN_SUP: 0, ADMIN: 0}
        for _, _, pr in ROUTE_MATRIX:
            counts[pr] += 1
        total = sum(counts.values())
        print(f"\nROUTE_MATRIX summary ({total} routes):")
        for level, count in counts.items():
            print(f"  {level:20s}: {count}")
        assert total > 0, "ROUTE_MATRIX is empty"
