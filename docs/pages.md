# Catalogue des pages — statut

Légende : F = Fonctionnel · P = Partiel · N = Non fonctionnel/stub · D = Doublon · A = À améliorer

## Public

| URL | Statut | Notes |
|-----|--------|-------|
| `/` | F | Accueil réservation |
| `/search/` | P | return_date ignoré |
| `/trips/<uuid>/` | P | peu de garde-fous statut |
| `/agencies/`, détail | F/D | doublon include |
| `/destinations/`, détail | F | |
| `/routes/`, détail | F | |
| `/verify/`, `/tickets/lookup/` | F/A | fuite PII |
| Légal / help / contact | F | |

## Auth / funnel

| URL | Statut |
|-----|--------|
| `/accounts/login|register|logout` | F |
| `/bookings/.../checkout/` | P |
| `/payments/start/` | P (stub prod-safe) |
| `/tickets/<number>/` | F/A |

## Voyageur `/traveler/`

| Page | Statut |
|------|--------|
| tickets, bookings, payments, reviews | F |
| support, notifications, profile | P |
| cancellations, refunds | P (après P1) |
| favorites, security | P |
| explore | D |

## Agence `/agency/`

| Page | Statut |
|------|--------|
| dashboard, bookings, sales, cash | F |
| counter, boarding | P |
| routes/trips/fleet/drivers | P → CRUD web |
| staff | P |
| commissions | F (après P0) |
| settings | P |

## Admin `/voyageromboadmin/`

| Page | Statut |
|------|--------|
| login, dashboard, audit | F |
| agencies create/edit/validate | P→F |
| commissions, settlements | F (après P0) |
| geography, subscriptions, support | P |
