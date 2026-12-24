# Étape 3 : le compte rendu et le post Instagram

Objectif : après chaque distribution, quelqu'un remplit un formulaire sur son téléphone. Une IA rédige un texte pour Instagram. Une personne voit l'aperçu, puis publie en un appui.

```
Formulaire (Airtable) → Texte (IA d'Airtable) → Email avec un lien
Lien → Aperçu (Make) → Bouton Publier → Instagram
```

Rien n'est publié sans cet appui.

## Qui fait quoi

- **Airtable** gère le formulaire, le texte et l'email. Le formulaire est déjà chez lui : l'automatisation part dès qu'il est envoyé, sans consommer de crédits Make.
- **Make** gère l'aperçu et la publication, car il sait publier sur Instagram.

L'offre gratuite d'Airtable comprend 500 crédits IA par mois. Dans Make, un aperçu coûte 3 crédits et une publication environ 5.

Avec le scénario Dons, celui-ci occupe les deux scénarios actifs de l'offre gratuite de Make.

## Avant de commencer

- Le compte Instagram de l'association est professionnel et relié à une **page Facebook**. Un profil Facebook personnel ne suffit pas.
- Dans la table Distributions de l'[étape 1](1-base-airtable.md), ajoute trois champs :

| Champ | Type | Remarque |
|---|---|---|
| Photo Instagram | Attachment | séparé du justificatif, qui n'est jamais publié |
| Texte Instagram | Long text | rempli par l'IA, modifiable avant publication |
| Publié sur Instagram | Checkbox | cochée par Make, empêche de publier deux fois |

## 1. Le formulaire

| Question | Obligatoire |
|---|---|
| Date de la distribution | oui |
| Quartier | oui |
| Nombre de repas ou colis distribués | oui |
| Kilos d'invendus récupérés | non |
| Nombre de bénévoles présents | non |
| Photo pour Instagram | non |
| Dépenses avancées : montant, qui a payé, photo du ticket | non |

En haut du formulaire, une phrase rappelle de ne rien écrire sur les personnes aidées, ni nom ni photo.

Dans « Quartier », écris un quartier, pas une rue. Le post sera public, et une adresse précise peut montrer où se trouvent les personnes aidées.

Avant de donner le lien à l'équipe, vérifie dans les réglages de partage qui peut remplir le formulaire.

## 2. Le scénario Make

Crée-le avant l'automatisation Airtable, qui a besoin de l'adresse de son webhook.

```
Webhook → Distribution (Airtable) → Si / sinon
    déjà publié              → page « déjà publié »
    photo ou texte manquant  → page « il manque la photo »
    bouton Publier appuyé    → Instagram → case cochée → page « c'est publié »
    sinon                    → page d'aperçu
```

1. **Webhooks, Custom webhook.** Son adresse est secrète : qui l'a, avec le lien d'une distribution, peut publier.
2. **Filtre « Lien valide » :** `id` correspond au motif `^rec[A-Za-z0-9]{14}$`.
3. **Airtable, Search records**, table Distributions, formule `RECORD_ID() = '{{1.id}}'`, limite 1.
4. **If-else**, avec ces branches dans cet ordre :

| Branche | Condition | Suite |
|---|---|---|
| Déjà publié | « Publié sur Instagram » existe | Webhook response |
| Incomplet | la photo **ou** le texte n'existe pas | Webhook response |
| Publier | `action` égal à `publier` | Instagram, puis Airtable, puis Webhook response |
| Sinon | aucune | Webhook response, avec l'aperçu |

5. **Instagram for Business, Create a photo post.** Choisis le compte de l'association dans la liste. La photo est l'adresse de la première pièce jointe, le texte est le champ « Texte Instagram ».
6. **Airtable, Update a record :** coche « Publié sur Instagram ».

Au moment de connecter Facebook, ne coche que la page et le compte Instagram de l'association. Vérifie ensuite le nom du compte choisi dans le module : si tu gères plusieurs pages, elles peuvent toutes apparaître.

### Les pages de réponse

Chaque **Webhook response** renvoie une petite page web, avec l'en-tête `Content-Type` à `text/html; charset=utf-8`.

Dans l'aperçu, le bouton est un formulaire qui rappelle le même webhook avec `action=publier` :

```html
<form method="get">
  <input type="hidden" name="id" value="{{2.id}}">
  <input type="hidden" name="action" value="publier">
  <button type="submit">Publier sur Instagram</button>
</form>
```

Le texte de l'IA passe par `escapeHTML()` avant d'être affiché.

### Deux réglages importants

- **Laisse Sequential processing désactivé.** Sinon Make répond « Accepted » et la page ne s'affiche pas.
- **Ajoute un gestionnaire d'erreur sur le module Instagram**, avec un Webhook response puis **Skip**. Si Instagram refuse la photo, la personne voit pourquoi.

## 3. L'automatisation Airtable

Dans Airtable, ouvre **Automations** et crée une automatisation avec un déclencheur et trois actions.

### Déclencheur : When a form is submitted

Choisis la table Distributions et le formulaire « Compte rendu de distribution ».

### Action 1 : Generate text (IA)

Colle ces consignes, puis remplace chaque repère entre accolades par le champ correspondant.

```
Tu écris les posts Instagram de l'association « Et s'ils avaient faim ». C'est une petite équipe bénévole qui récupère des invendus à Paris et les distribue, sous forme de repas et de colis, à des personnes qui vivent à la rue.

Écris le texte d'un post à partir de ce compte rendu de distribution :
- Date : {Date}
- Quartier : {Quartier}
- Nombre de repas et colis distribués : {Repas distribués}
- Kilos d'invendus récupérés : {Produits sauvés (kg)}
- Nombre de bénévoles présents : {Bénévoles présents}

Règles :
- Utilise seulement ces informations. N'invente rien : ni chiffre, ni anecdote, ni citation, ni nom de partenaire. Si une information est vide, n'en parle pas.
- Ne décris aucune personne aidée et ne raconte pas de rencontre.
- Écris la date en toutes lettres, par exemple « le 12 mars ». N'écris pas « ce soir » ni « hier ».
- Écris « repas et colis », jamais « repas ou colis ».
- Si le nombre de bénévoles est vide ou égal à 1, n'écris pas ce nombre et remercie « notre équipe ». À partir de 2, tu peux le donner, par exemple « nous étions 5 bénévoles », et remercier les bénévoles.
- N'écris jamais de double forme comme « une bénévole ou un bénévole ».
- Dis « nous ». Le ton est simple et chaleureux, sans apitoiement et sans grandes formules. Écris comme on parle, pas comme un rapport.
- 80 mots au maximum, en phrases courtes. Si le compte rendu est court, le texte est court aussi. Un emoji au maximum.
- À la fin, invite les gens à nous écrire en message privé s'ils veulent aider.
- Ne parle pas de dons d'argent ni d'impôts.
- Sépare les paragraphes par une ligne vide. Termine par une ligne de trois à cinq hashtags en français.
- Réponds seulement avec le texte du post, sans titre, sans guillemets et sans mise en forme.
```

Ne donne à l'IA ni les dépenses, ni le nom de la personne qui a payé : elle n'en a pas besoin.

### Action 2 : Update record

Enregistre la réponse de l'IA dans « Texte Instagram ».

### Action 3 : Send email

- Destinataire : la personne qui relit
- Objet : `Post Instagram à relire : distribution`, suivi du champ Quartier
- Message : le texte proposé, et le lien `ADRESSE_DU_WEBHOOK?id=` suivi de l'identifiant de la ligne

Précise dans l'email de ne pas le transférer.

Allume ensuite l'automatisation. Si tu la modifies plus tard, valide la mise à jour dans Airtable : sans cela, l'ancienne version continue de tourner.

## Les tests

Avec des distributions fictives.

| Test | Résultat |
|---|---|
| Formulaire envoyé | texte enregistré dans la ligne et email reçu en quelques secondes |
| Aperçu avec une photo carrée | photo, texte et bouton affichés |
| Aperçu avec une photo PNG trop haute | deux avertissements affichés |
| Aucune photo | page « il manque la photo », rien n'est publié |
| Photo ajoutée ensuite dans Airtable | l'aperçu s'affiche après rechargement |
| Post marqué comme déjà publié | page « déjà publié », rien n'est publié |
| Fichier qui n'est pas une image | refus d'Instagram expliqué, case non cochée |
| Lien non valide | arrêt au premier filtre |
| **Publication réelle** | **pas encore faite** |

Le premier texte de l'IA était juste mais lourd : « Une bénévole ou un bénévole était présent ». Après correction des consignes, le deuxième essai a donné :

> Le 24 décembre, nous avons distribué 10 repas et colis rue Lafayette.
>
> Nous étions 2 bénévoles. Merci à notre équipe pour sa présence !
>
> Vous voulez nous aider ? Écrivez-nous en message privé.
>
> #Solidarité #Paris #Bénévolat #AntiGaspillage

Cet essai contenait un nom de rue. C'est ce qui a mené au conseil d'écrire seulement le quartier.

## Limites connues

- Une IA peut se tromper : relis chaque texte avant de le publier.
- Instagram demande une photo JPEG de moins de 8 Mo, carrée ou horizontale. Une photo verticale ne doit pas dépasser le format 4:5.
- Une seule photo par post.
- La règle pour un seul bénévole n'a pas encore été revérifiée.
- Si une ligne est ajoutée directement dans la table, sans passer par le formulaire, aucun texte n'est proposé.
