from fastapi import APIRouter, Depends
from fastapi.routing import APIRoute
from app.core.rbac import PRIVILEGED_ROLES
from app.dependencies.auth import require_roles
from app.routers import logs_router, climate_router, sig_router
from app.routers import audit_router
from app.routers import anomaly_router
from app.routers import login_monitoring_router
from app.routers.references import wilaya_router, commune_router, niveau_instruction_router, formation_agricole_router, statut_juridique_router, type_accessibilite_router, mode_exploitation_router, statut_terre_router, type_superficie_router, source_energie_type_router, categorie_culture_router, type_culture_router, type_arbre_router, type_animal_router, categorie_bovin_router, type_aviculture_router, type_ruche_router, categorie_batiment_router, type_batiment_router, type_materiel_router, type_ouvrage_eau_router, mode_irrigation_router, mode_stockage_eau_router, type_travail_router, type_temps_travail_router, sexe_router, type_assurance_router, nature_exploitant_router, type_activite_router, type_telephone_router, recensement_status_router, type_financement_router, type_credit_bancaire_router, type_soutien_public_router, type_assurance_agricole_router, type_etablissement_proximite_router, type_ecoulement_router, type_marche_router, type_organisation_agricole_router
from app.routers import exploitants_router, exploitations_router, blocks_router, campaigns_router, dossier_workflow_router, territory_router
from app.routers import admin_db_router
from app.routers.recensements import recensement_router, superficies_router, cultures_router, cheptel_router, batiments_router, eau_router, financement_router, assurances_router, environnement_router

_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def _protect_writes(router: APIRouter) -> None:
    """Add privileged-role dependency to all non-GET routes in a router."""
    dep = Depends(require_roles(*PRIVILEGED_ROLES))
    for route in router.routes:
        if isinstance(route, APIRoute) and route.methods and not route.methods.issubset(_SAFE_METHODS):
            route.dependencies.append(dep)


# ---------------------------------------------------------------------------
# ref_router — reference/lookup tables
#   GET endpoints: public (mounted without auth in main.py)
#   POST / PUT / DELETE: privileged roles only (protected via _protect_writes)
# ---------------------------------------------------------------------------
_reference_modules = [
    wilaya_router, commune_router, niveau_instruction_router, formation_agricole_router,
    statut_juridique_router, type_accessibilite_router, mode_exploitation_router,
    statut_terre_router, type_superficie_router, source_energie_type_router,
    categorie_culture_router, type_culture_router, type_arbre_router, type_animal_router,
    categorie_bovin_router, type_aviculture_router, type_ruche_router,
    categorie_batiment_router, type_batiment_router, type_materiel_router,
    type_ouvrage_eau_router, mode_irrigation_router, mode_stockage_eau_router,
    type_travail_router, type_temps_travail_router, sexe_router, type_assurance_router,
    nature_exploitant_router, type_activite_router, type_telephone_router,
    recensement_status_router, type_financement_router, type_credit_bancaire_router,
    type_soutien_public_router, type_assurance_agricole_router,
    type_etablissement_proximite_router, type_ecoulement_router, type_marche_router,
    type_organisation_agricole_router,
]

ref_router = APIRouter()
for _mod in _reference_modules:
    _protect_writes(_mod.router)
    ref_router.include_router(_mod.router)


# ---------------------------------------------------------------------------
# public_api_router — public utility endpoints (no auth dependency in main.py)
# ---------------------------------------------------------------------------
public_api_router = APIRouter()
public_api_router.include_router(logs_router.router)
public_api_router.include_router(climate_router.router)
public_api_router.include_router(sig_router.router)


# ---------------------------------------------------------------------------
# api_router — business routes (all require authentication via main.py)
# ---------------------------------------------------------------------------
api_router = APIRouter()
api_router.include_router(territory_router.router, prefix="/auth")
api_router.include_router(campaigns_router.router)
api_router.include_router(dossier_workflow_router.router)
api_router.include_router(audit_router.router)
api_router.include_router(anomaly_router.router)
api_router.include_router(login_monitoring_router.router)
api_router.include_router(exploitants_router.router)
api_router.include_router(exploitations_router.router)
api_router.include_router(blocks_router.router)
api_router.include_router(recensement_router.router)
api_router.include_router(superficies_router.router)
api_router.include_router(cultures_router.router)
api_router.include_router(cheptel_router.router)
api_router.include_router(batiments_router.router)
api_router.include_router(eau_router.router)
api_router.include_router(financement_router.router)
api_router.include_router(assurances_router.router)
api_router.include_router(environnement_router.router)
api_router.include_router(admin_db_router.router)

# Routers package