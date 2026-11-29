# Permissions VoyageRombo

## Types utilisateur

| `user_type` | Accès |
|-------------|-------|
| `platform_admin` | `/voyageromboadmin/` uniquement |
| `agency_staff` | `/agency/` via membership |
| `traveler` | public + `/traveler/` |

## Rôles agence (`AgencyMembership.Role`)

| Rôle | Capacités |
|------|-----------|
| `agency_admin` | Tout (directeur) |
| `commercial` | réservations, ventes, bookings |
| `counter` | guichet, caisse |
| `fleet` | bus, chauffeurs, trajets/voyages |
| `controller` | embarquement, devices |
| `accountant` | finance, caisse lecture, commissions |
| `driver` | lecture de ses voyages (si lié) |

## Enforcement

- Mixins web : `AgencyRoleRequiredMixin` + `required_roles`
- API : `HasAgencyRole`
- Menu filtré selon le rôle
- Admin plateforme : `SuperAdminRequiredMixin`

## Matrice minimale (écriture)

- Staff create/edit : `agency_admin`
- Counter sale / cash open : `agency_admin`, `counter`, `commercial`
- Boarding : `agency_admin`, `controller`
- Fleet/trips CRUD : `agency_admin`, `fleet`
- Finance/commissions view : `agency_admin`, `accountant`, `counter`
