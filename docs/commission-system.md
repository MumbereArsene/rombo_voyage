# Système de commissions

## Principe

VoyageRombo prélève une commission sur **chaque billet / vente confirmée**.

## Règles (`CommissionRule`)

Priorité de résolution :

1. Règle **par agence** (+ canal optionnel)
2. Règle **globale** (+ canal optionnel)
3. Défaut plateforme (`DEFAULT_COMMISSION_*`)

Types : `fixed` (montant/billet) ou `percent` (% du montant vente).

## Snapshot (`CommissionEntry`)

Créé **uniquement** à confirmation paiement SUCCESS :

- `gross_amount`, `commission_amount`, `agency_net_amount`
- `rule` utilisée, `ticket_count`, `channel`, `status` (due / settled / reversed)
- Immuable (pas de delete ; reverse via nouvelle écriture)

## Règlements (`CommissionSettlement`)

Admin enregistre un paiement d’agence (période, montant, référence).  
Lie les `CommissionEntry` concernées → statut `settled`.

## Affichage

- **Admin** : config règles, soldes par agence, historique règlements
- **Agence** : commissions dues / réglées / solde
