# Audit VoyageRombo

Date : 2026-11-29  
Stack : Django 5.2 + templates + DRF, multi-tenant `agency_id`

## Synthèse

Plateforme V1 de billetterie multi-agences déjà structurée (recherche, booking, tickets QR, guichet, caisse, admin custom).  
**Incomplet** pour un modèle économique à commission : pas de ledger commissions, RBAC faible, paiements stub, réservations PENDING qui bloquent l’inventaire, un seul bus par trip.

## Architecture

25 apps sous `backend/apps/` : accounts, agencies, subscriptions, geography, destinations, routes, fleet, drivers, trips, seats, bookings, sales, tickets, boarding, offline_sync, payments, finance, cash_register, partnerships, reviews, notifications, support, reports, audit, core.

Isolation : `AgencyScopedModel` + `CurrentAgencyMiddleware` (première membership active). Scoping **opt-in** via `.for_agency()`.

## Fonctionnel (conserver)

- Création agence + responsable (admin)
- Staff agence (`agency_admin`)
- Recherche multi-agences
- Lock sièges `select_for_update` + booking atomique
- Pipeline guichet → ticket → sale → caisse
- Ticket QR/PDF, verify/lookup
- Embarquement manuel, devices (backend)
- Caisse open/close
- Dashboard admin `/voyageromboadmin/` (Django admin retiré)

## Écarts critiques

| Domaine | État |
|---------|------|
| Commissions | Manquant (champs morts) |
| Multi-bus | Manquant (`Trip.bus` unique) |
| RBAC | Partiel (seul staff vérifie le rôle) |
| CRUD exploitation web | Read-only |
| Paiement online | Stub + webhook non signé |
| Expiry booking | Non fonctionnel |
| Cancel/refund | Manquant |
| Embarquement tenant | Cross-agence possible |
| Sale online | Non créée |

## Risques P0

1. Webhook paiement `AllowAny` → billets frauduleux  
2. PENDING permanent → places perdues  
3. Boarding sans check `ticket.agency`  
4. Pas de système commission  
5. Trip create sans ownership route/bus/driver  
6. Ticket public sans preuve d’identité  

## Classification pages

Voir `docs/pages.md`.
