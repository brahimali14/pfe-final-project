"""
Central RBAC definitions for the Recensement Agricole platform.

All role names, role sets, and ownership-check helpers live here so that
the rest of the codebase has a single source of truth and never needs to
hard-code role strings.
"""

from enum import Enum

from sqlalchemy.orm import Session


class RoleEnum(str, Enum):
    """Canonical role identifiers.

    Because RoleEnum inherits from str, enum members can be passed directly
    to ``require_roles()`` and compared with raw strings without conversion.
    """

    ADMIN = "admin"
    SUPERVISOR = "supervisor"
    CONTROLEUR = "controleur"
    AGENT = "agent"


# ---------------------------------------------------------------------------
# Pre-computed role sets — import these instead of repeating inline sets.
# ---------------------------------------------------------------------------

#: Roles that have elevated (privileged) access beyond basic agent operations.
#: Used in owner-or-privileged checks and reference-table write protection.
PRIVILEGED_ROLES: frozenset[str] = frozenset(
    {RoleEnum.ADMIN, RoleEnum.SUPERVISOR, RoleEnum.CONTROLEUR}
)

#: Roles that can create/manage campaigns.
#: Controleurs are intentionally excluded — they can only read campaigns and submit dossiers.
CAMPAIGN_MANAGER_ROLES: frozenset[str] = frozenset(
    {RoleEnum.ADMIN, RoleEnum.SUPERVISOR}
)

#: Roles allowed to access monitoring & login-monitoring pages.
MONITORING_ROLES: frozenset[str] = frozenset(
    {RoleEnum.ADMIN, RoleEnum.SUPERVISOR, RoleEnum.CONTROLEUR}
)

#: Roles allowed to access login-attempt monitoring specifically.
LOGIN_MONITORING_ROLES: frozenset[str] = frozenset(
    {RoleEnum.ADMIN, RoleEnum.SUPERVISOR}
)


# ---------------------------------------------------------------------------
# Shared helper — avoids duplicating the DB-query pattern in every router.
# ---------------------------------------------------------------------------

def is_privileged(db: Session, user) -> bool:  # type: ignore[type-arg]
    """Return True if *user* holds at least one role from PRIVILEGED_ROLES."""
    from app.services.auth_service import AuthService  # noqa: PLC0415

    roles = {role.lower() for role in AuthService.get_user_roles(db, user.id)}
    return bool(roles.intersection(PRIVILEGED_ROLES))


def is_campaign_manager(db: Session, user) -> bool:  # type: ignore[type-arg]
    """Return True if *user* can create/manage campaigns (ADMIN or SUPERVISOR only)."""
    from app.services.auth_service import AuthService  # noqa: PLC0415

    roles = {role.lower() for role in AuthService.get_user_roles(db, user.id)}
    return bool(roles.intersection(CAMPAIGN_MANAGER_ROLES))


def is_admin(db: Session, user) -> bool:  # type: ignore[type-arg]
    """Return True if *user* has the ADMIN role."""
    from app.services.auth_service import AuthService  # noqa: PLC0415

    roles = {role.lower() for role in AuthService.get_user_roles(db, user.id)}
    return RoleEnum.ADMIN in roles
