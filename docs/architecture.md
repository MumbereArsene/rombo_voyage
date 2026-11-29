# Architecture VoyageRombo

## Couches

- **Web** : Django templates (public COA, traveler, agency, superadmin)
- **API** : DRF + JWT (`/api/v1/`)
- **Services** : logique métier dans `apps/*/services/`
- **Jobs** : Celery + management commands

## Multi-tenant

```
User ──< AgencyMembership >── Agency
Agency ──< Route, Bus, Driver, Trip, Booking, Payment, Ticket, Sale, …
```

Middleware attache `request.agency` / `request.agency_membership`.  
Toutes les écritures doivent valider l’appartenance des FK à l’agence courante.

## Flux vente

```
Recherche → Trip → create_booking (sièges RESERVED)
  → initiate_payment
  → confirm_payment_from_provider (serveur uniquement)
  → confirm_booking_paid → tickets + Sale + CommissionEntry
```

Guichet : même pipeline via `create_counter_sale`.

## Concepts métier

| Concept | Modèle |
|---------|--------|
| Trajet | `Route` |
| Voyage / départ | `Trip` (+ `TripBusAssignment` multi-bus) |
| Bus | `Bus` |
| Place | `Seat` |
| Réservation | `Booking` + `BookingSeat` |
| Vente | `Sale` |
| Commission | `CommissionRule` / `CommissionEntry` / `Settlement` |

## Déploiement

Docker → Railway (`entrypoint.sh` : migrate, `seed_admin`, collectstatic).  
Health : `/healthz/`. Admin custom : `/voyageromboadmin/`.
