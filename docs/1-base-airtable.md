# Étape 1 : la base Airtable

Une base avec trois tables. Les noms de champs servent dans Make : si tu en changes un, corrige aussi le scénario.

## Table Donateurs

| Champ | Type | Remarque |
|---|---|---|
| Email | Email | premier champ de la table, sert de clé |
| Prénom | Single line text | |
| Nom | Single line text | |
| Accepte les nouvelles | Checkbox | à cocher seulement avec l'accord de la personne |
| Dons | Link to another record | créé automatiquement par le champ Donateur de la table Dons |
| Total donné | Rollup de Dons, champ Montant, `SUM(values)` | format à régler : 2 décimales |
| Premier don | Rollup de Dons, champ Date, `MIN(values)` | format à régler : date européenne |

## Table Dons

| Champ | Type | Remarque |
|---|---|---|
| ID paiement | Single line text | premier champ de la table, sert de clé |
| Montant | Currency, € | |
| Date | Date | |
| ID commande | Single line text | relie les échéances d'un même don mensuel |
| Échéance | Number, entier | 1 pour un don unique |
| Attestation | URL | lien fourni par HelloAsso |
| Remerciement envoyé | Checkbox | cochée par Make après l'envoi |
| Donateur | Link to another record vers Donateurs | |

## Table Distributions

| Champ | Type | Remarque |
|---|---|---|
| Date | Date | premier champ de la table |
| Quartier | Single line text | |
| Repas distribués | Number, entier | |
| Produits sauvés (kg) | Number, 1 décimale | |
| Bénévoles présents | Number, entier | |
| Dépenses avancées | Currency, € | |
| Avancées par | Single line text | |
| Justificatif | Attachment | photo du ticket de caisse |

Aucun champ sur les personnes aidées, et pas de photo d'elles.

## Vérification faite

Avec un donateur fictif : un don de 20 € envoyé deux fois n'a créé qu'une ligne, la case « Remerciement envoyé » est restée cochée au deuxième envoi, et après un don de 10 € le total affichait 30 €.
