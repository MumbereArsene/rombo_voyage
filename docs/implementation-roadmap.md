# Roadmap d’implémentation

## P0 — Sécurité & métier

1. Expiration bookings PENDING + restauration sièges  
2. Paiements : webhook signé, stub seulement si `PAYMENT_STUB=1`  
3. Boarding tenant-safe + ownership trip FK  
4. RBAC serveur + menu filtré  
5. App `commissions` (rules, entries, settlements)  
6. Sale unifiée ONLINE + snapshot commission  

## P1 — Exploitation

7. `TripBusAssignment` multi-bus  
8. CRUD web agence (routes, trips, fleet, drivers, destinations)  
9. Admin : validate/suspend, géo, support, commissions UI  
10. Annulation / remboursement traçable  
11. Parcours voyageur (cancel, password, KPI)  

## P2 — Confort

12. Sidebar agence icons  
13. QR caméra / offline minimal  
14. Nettoyage doublons URLs  
15. Pagination / validation recherche  
16. Tests élargis  

## Ordre de livraison

Docs → expiry → payment/boarding → RBAC → commissions/sale → multi-bus → CRUD → cancel → UX/tests
