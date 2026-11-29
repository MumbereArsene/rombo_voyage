"""Role capability matrix for agency staff."""

from apps.agencies.models import AgencyMembership

Role = AgencyMembership.Role

# Capability -> allowed roles
ROLE_CAPS = {
    "dashboard": {
        Role.AGENCY_ADMIN,
        Role.COMMERCIAL,
        Role.COUNTER,
        Role.FLEET,
        Role.CONTROLLER,
        Role.ACCOUNTANT,
        Role.DRIVER,
    },
    "staff": {Role.AGENCY_ADMIN},
    "settings": {Role.AGENCY_ADMIN},
    "destinations": {Role.AGENCY_ADMIN, Role.FLEET, Role.COMMERCIAL},
    "routes": {Role.AGENCY_ADMIN, Role.FLEET, Role.COMMERCIAL},
    "trips": {Role.AGENCY_ADMIN, Role.FLEET, Role.COMMERCIAL},
    "fleet": {Role.AGENCY_ADMIN, Role.FLEET},
    "drivers": {Role.AGENCY_ADMIN, Role.FLEET},
    "counter": {Role.AGENCY_ADMIN, Role.COUNTER, Role.COMMERCIAL},
    "bookings": {Role.AGENCY_ADMIN, Role.COUNTER, Role.COMMERCIAL, Role.ACCOUNTANT},
    "sales": {Role.AGENCY_ADMIN, Role.COUNTER, Role.COMMERCIAL, Role.ACCOUNTANT},
    "boarding": {Role.AGENCY_ADMIN, Role.CONTROLLER},
    "devices": {Role.AGENCY_ADMIN, Role.CONTROLLER},
    "finance": {Role.AGENCY_ADMIN, Role.ACCOUNTANT},
    "cash": {Role.AGENCY_ADMIN, Role.COUNTER, Role.ACCOUNTANT},
    "commissions": {Role.AGENCY_ADMIN, Role.ACCOUNTANT},
    "partnerships": {Role.AGENCY_ADMIN},
    "reviews": {Role.AGENCY_ADMIN, Role.COMMERCIAL},
}


def role_allows(role: str, capability: str) -> bool:
    allowed = ROLE_CAPS.get(capability)
    if not allowed:
        return role == Role.AGENCY_ADMIN
    return role in allowed
