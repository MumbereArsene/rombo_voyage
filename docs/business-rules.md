# Règles métier VoyageRombo

## Ventes centralisées

Toute vente officielle (web, guichet, agent) **doit** être dans la plateforme : booking, paiement, billet, commission. Pas de vente hors système.

## Réservation vs vente

- **Réservation PENDING** : places réservées temporairement (`expires_at`).
- **Vente confirmée** : paiement SUCCESS → booking PAID → tickets → Sale → CommissionEntry.
- Une réservation non payée **n’engendre pas** de commission définitive.
- À expiration : sièges AVAILABLE, `available_seats` restauré, statut EXPIRED.

## Inventaire

- Lock temporaire (TTL) puis RESERVED à la création booking.
- Pas de double réservation (row lock Postgres).
- Capacité = somme des affectations bus d’un départ.

## Finances

Distinguer :

- Montant billet (`Sale.amount`)
- Montant encaissé (`Payment.amount`)
- Commission calculée / exigible / réglée
- Solde dû plateforme
- Net agence

Interdit : supprimer une transaction financière validée. Annulation = écritures correctives + audit.

## Embarquement

Billet ISSUED, même agence, bon voyage, non déjà USED. Enregistrer `BoardingRecord`.

## Isolation

Un membre d’agence n’accède jamais aux données d’une autre agence sans autorisation explicite.
