# Étape 2 : le scénario Dons

Objectif : un don arrive sur HelloAsso, il est enregistré dans Airtable et la personne reçoit un remerciement.

On construit et on teste avec de fausses notifications. HelloAsso n'est branché qu'à la fin.

L'interface de Make est en anglais et le nom exact d'un module peut différer un peu de celui écrit ici.

Dans les réglages du scénario, active **Sequential processing** : les dons sont traités un par un, ce qui évite de créer deux fois le même donateur.

## Les cinq modules

```
Webhook → Donateur (Airtable) → Don (Airtable) → Email (Brevo) → Case cochée (Airtable)
```

### 1. Webhooks, Custom webhook

1. Dans Make, crée un scénario, clique sur « + », choisis **Webhooks** puis **Custom webhook**.
2. Enregistre et copie l'adresse. **Cette adresse est secrète** : qui la connaît peut envoyer de faux dons.

### Filtre entre 1 et 2 : « Paiement validé »

HelloAsso prévient aussi pour les commandes et les paiements refusés. On ne garde que :

- `eventType` égal à `Payment`
- **et** `data.state` égal à `Authorized`
- **et** `data.order.formType` égal à `Donation`

### 2. Airtable, Bulk upsert records (advanced), table Donateurs

« Upsert » veut dire : mets à jour la ligne si elle existe, crée-la sinon. Ne prends pas le module simple « Upsert a record » : il exige l'identifiant de la ligne, que l'on ne connaît pas encore.

- Mode : **Enter manually**. En mode liste, Make ne propose pas un champ de type Email comme clé.
- Fields to Merge on : `Email`
- Email : `lower(data.payer.email)`
- Prénom : `data.payer.firstName`
- Nom : `data.payer.lastName`

### 3. Airtable, Bulk upsert records (advanced), table Dons

- Mode : **Enter manually**
- Fields to Merge on : `ID paiement`
- ID paiement : `toString(data.id)`. Sans `toString`, Airtable refuse la valeur : le champ attend du texte et HelloAsso envoie un nombre.
- Donateur, type « Multiple values » : l'identifiant de ligne (`id`) renvoyé par le module 2
- Montant : `data.amount / 100` (HelloAsso envoie des centimes : 2000 pour 20 €)
- Date : `formatDate(data.date; "YYYY-MM-DD"; "Europe/Paris")`
- ID commande : `toString(data.order.id)`
- Échéance : `data.installmentNumber`
- Attestation : `data.paymentReceiptUrl`

Ne remplis pas « Remerciement envoyé » ici : un doublon la décocherait.

### Filtre entre 3 et 4 : « Pas encore remercié, première échéance »

- « Remerciement envoyé » (sortie du module 3) : **Does not exist**
- **et** `data.installmentNumber` égal à `1`

Airtable n'envoie pas une case vide : elle est absente de la sortie, pas égale à `false`.

### 4. Brevo, Send an Email

- Destinataire : `data.payer.email`
- Objet : `Merci, votre don est bien arrivé`
- Contenu HTML : celui de `emails/remerciement.html`
- Expéditeur et adresse de réponse : ceux de l'association

La clé Brevo utilisée par Make doit avoir accès à « Email transactionnel ». Sinon l'envoi échoue avec `permission_denied`.

Sans nom de domaine authentifié, Brevo remplace l'adresse d'expédition par une adresse en `brevosend.com`. C'est suffisant pour tester. Avant les vrais dons, authentifie le domaine de l'association dans Brevo.

N'écris rien sur une réduction d'impôt tant que l'association n'a pas la certitude de pouvoir délivrer des reçus fiscaux.

### 5. Airtable, Update a Record sur la table Dons

- Record ID : celui du module 3
- Remerciement envoyé : `true`

## Les tests

Mets ton adresse à la place de `REMPLACE_PAR_TON_EMAIL` dans les fichiers de `exemples/`, active le scénario, puis envoie chaque fichier au webhook :

```bash
curl -X POST "ADRESSE_DU_WEBHOOK" \
  -H "Content-Type: application/json" \
  -d @exemples/1-don-unique.json
```

Sans Terminal, un deuxième scénario Make peut faire l'envoi : un module **HTTP, Make a request** en POST, avec le contenu du fichier.

| Test | Résultat attendu |
|---|---|
| `1-don-unique.json` | un donateur, un don de 20 €, un email, case cochée |
| `1-don-unique.json` une deuxième fois | rien de nouveau, **pas d'email** |
| `2-don-mensuel-echeance-2.json` | même donateur, un don de 10 €, **pas d'email** |
| `3-paiement-refuse.json` | arrêt au premier filtre |
| `4-commande.json` | arrêt au premier filtre |

Le total du donateur doit alors afficher 30 €.

## Brancher HelloAsso

1. Supprime les lignes de test, puis active le scénario dans Make.
2. Dans HelloAsso : **Mon compte**, **Intégrations et API**, champ **Mon URL de callback**. Si une adresse s'y trouve déjà, ne l'écrase pas : elle sert sans doute au site.
3. Colle l'adresse du webhook et enregistre.
4. Fais un petit don réel sur ton propre formulaire et vérifie la ligne dans Airtable, montant compris.
5. Au premier don mensuel réel, vérifie que « Échéance » passe bien à 2 le mois suivant.

## Publier sur GitHub

1. Dans la liste des scénarios de Make, ouvre le menu à trois points de la ligne, puis **Export blueprint**. Crée un dossier `prive/` dans le projet et range le fichier dedans : Git l'ignore.
2. Nettoie-le :

```bash
python3 scripts/nettoyer_blueprint.py prive/dons.blueprint.json make/dons.blueprint.json
```

3. Relis le résultat, puis publie. Remets aussi `REMPLACE_PAR_TON_EMAIL` dans les exemples.

## Limites connues

- Un remboursement n'est pas répercuté : corrige la ligne à la main.
- Un faux envoi vers l'adresse du webhook serait enregistré. L'étape 5 ajoute un contrôle auprès de l'API HelloAsso.
