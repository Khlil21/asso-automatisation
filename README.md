# Automatisation d'une association d'aide alimentaire

Système sans code pour **Et s'ils avaient faim**, association parisienne qui lutte contre le gaspillage alimentaire et distribue des repas aux personnes sans abri.

L'équipe est petite et bénévole. Le but est que chaque don soit enregistré et remercié sans ressaisie, et que l'association sache chaque mois ce qu'elle a collecté et distribué.

## Fonctionnement

```mermaid
flowchart LR
    H[HelloAsso<br/>un don arrive] -->|webhook| M1[Make<br/>scénario Dons]
    M1 --> A[(Airtable<br/>donateurs, dons,<br/>distributions)]
    M1 --> B[Brevo<br/>email de remerciement]
    F[Formulaire Airtable<br/>après chaque distribution] --> A
    A --> M2[Make<br/>scénario Bilan mensuel]
    M2 --> E[Bilan envoyé à l'équipe]
```

Le formulaire de distribution et le bilan mensuel sont prévus, pas encore construits.

| Outil | Rôle | Offre |
|---|---|---|
| HelloAsso | Collecte des dons | gratuite |
| Make | Enchaînement des étapes | gratuite : 1 000 crédits par mois, 2 scénarios actifs |
| Airtable | Base de données et formulaire | gratuite : 1 000 lignes par base |
| Brevo | Envoi des emails | gratuite : 300 emails par jour |

## Avancement

- [x] **Étape 1.** Base Airtable : [docs/1-base-airtable.md](docs/1-base-airtable.md)
- [x] **Étape 2.** Scénario Dons, testé avec de faux dons : [docs/2-scenario-dons.md](docs/2-scenario-dons.md)
- [ ] **Mise en service.** Domaine de l'association authentifié dans Brevo, puis webhook branché sur HelloAsso
- [ ] **Étape 3.** Formulaire de distribution
- [ ] **Étape 4.** Bilan mensuel
- [ ] **Étape 5.** Contrôle des paiements par l'API HelloAsso et alertes d'erreur

## Choix de conception

- **Un don reçu deux fois n'est enregistré qu'une fois.** L'identifiant du paiement sert de clé, et une case « Remerciement envoyé » empêche un deuxième email.
- **Un don mensuel ne déclenche qu'un seul remerciement**, à la première échéance.
- **Aucune donnée sur les personnes aidées** : ni nom, ni photo. Le formulaire de distribution ne compte que des repas.
- **Le strict nécessaire sur les donateurs** : l'adresse postale et la date de naissance transmises par HelloAsso ne sont pas conservées.

## Contenu du dépôt

- `docs/` : construction pas à pas
- `emails/` : email de remerciement, à coller dans le module Brevo de Make
- `exemples/` : notifications HelloAsso fictives, pour tester sans vrai don
- `make/dons.blueprint.json` : le scénario Dons, exporté et nettoyé
- `scripts/nettoyer_blueprint.py` : retire les identifiants et données personnelles d'un export Make avant publication

Le dépôt ne contient ni clé, ni donnée réelle.

## Réutiliser le scénario

1. Crée la base Airtable en suivant l'étape 1.
2. Dans Make, crée un scénario, puis importe `make/dons.blueprint.json` avec **Import blueprint**.
3. Dans chaque module, choisis tes propres connexions. Dans le premier, crée un webhook.
4. Remplace les repères : `<ID_BASE_AIRTABLE>`, `<ID_TABLE_AIRTABLE>` et `<EMAIL>`. Dans le dernier module, choisis la table Dons et mets « Remerciement envoyé » à `true`.
