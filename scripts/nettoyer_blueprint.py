#!/usr/bin/env python3
"""Nettoie un blueprint Make avant de le publier sur GitHub.

Un blueprint exporté depuis Make peut contenir des identifiants de connexion,
l'adresse du webhook, des libellés avec une adresse email, voire des exemples
de données reçues. Ce script retire tout cela et produit une copie publiable.

Utilisation :
    python3 scripts/nettoyer_blueprint.py prive/dons.blueprint.json make/dons.blueprint.json
    python3 scripts/nettoyer_blueprint.py --verifier make/dons.blueprint.json

Aucune dépendance à installer : Python 3.9 ou plus suffit.
"""

import argparse
import json
import re
import sys
from pathlib import Path

# Clés supprimées avec tout leur contenu.
CLES_SUPPRIMEES = {
    "__IMTCONN__",  # identifiant de la connexion à une app
    "__IMTHOOK__",  # identifiant d'un webhook
    "hook",         # webhook personnalisé
    "restore",      # libellés d'affichage (nom de connexion, souvent avec l'email)
    "sample",       # exemples de données reçues
    "samples",
}

# Textes sensibles remplacés là où ils apparaissent. L'ordre compte :
# les clés d'API d'abord, les motifs plus généraux ensuite.
MOTIFS = [
    ("jeton Airtable", re.compile(r"pat[A-Za-z0-9]{14}\.[A-Za-z0-9]{32,}"), "JETON_AIRTABLE"),
    ("clé Brevo", re.compile(r"xkeysib-[A-Za-z0-9-]{20,}"), "CLE_BREVO"),
    ("adresse de webhook", re.compile(r"https://hook\.[a-z0-9.-]*make\.com/[A-Za-z0-9]+"), "URL_WEBHOOK"),
    ("adresse email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "EMAIL"),
    ("téléphone", re.compile(r"(?<!\d)(?:\+33\s?|0)[1-9](?:[\s.-]?\d{2}){4}(?!\d)"), "TELEPHONE"),
    ("base Airtable", re.compile(r"\bapp[A-Za-z0-9]{14}\b"), "ID_BASE_AIRTABLE"),
    ("ligne Airtable", re.compile(r"\brec[A-Za-z0-9]{14}\b"), "ID_LIGNE_AIRTABLE"),
    ("table Airtable", re.compile(r"\btbl[A-Za-z0-9]{14}\b"), "ID_TABLE_AIRTABLE"),
    ("champ Airtable", re.compile(r"\bfld[A-Za-z0-9]{14}\b"), "ID_CHAMP_AIRTABLE"),
]


def nettoyer(noeud, journal, chemin=""):
    """Renvoie une copie nettoyée du JSON et note chaque retrait dans `journal`."""
    if isinstance(noeud, dict):
        propre = {}
        for cle, valeur in noeud.items():
            ici = f"{chemin}.{cle}" if chemin else cle
            if cle in CLES_SUPPRIMEES:
                journal.append((ici, "clé supprimée"))
                continue
            propre[nettoyer(cle, journal, ici)] = nettoyer(valeur, journal, ici)
        return propre
    if isinstance(noeud, list):
        return [nettoyer(v, journal, f"{chemin}[{i}]") for i, v in enumerate(noeud)]
    if isinstance(noeud, str):
        for nom, motif, remplacement in MOTIFS:
            noeud, combien = motif.subn(f"<{remplacement}>", noeud)
            if combien:
                journal.append((chemin, nom))
    return noeud


def main():
    parser = argparse.ArgumentParser(description="Nettoie un blueprint Make avant publication.")
    parser.add_argument("source", type=Path, help="blueprint exporté depuis Make")
    parser.add_argument("sortie", type=Path, nargs="?", help="copie nettoyée à créer")
    parser.add_argument("--verifier", action="store_true",
                        help="ne crée rien, signale seulement ce qui resterait à retirer")
    args = parser.parse_args()

    if not args.verifier and args.sortie is None:
        parser.error("indique le fichier de sortie, ou utilise --verifier")
    if args.sortie and args.sortie.resolve() == args.source.resolve():
        parser.error("la sortie doit être un autre fichier que la source")

    try:
        blueprint = json.loads(args.source.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"Fichier introuvable : {args.source}")
    except json.JSONDecodeError as erreur:
        sys.exit(f"{args.source} n'est pas un JSON valide : {erreur}")

    journal = []
    propre = nettoyer(blueprint, journal)

    for chemin, raison in journal:
        print(f"  - {chemin} : {raison}")

    if args.verifier:
        if journal:
            sys.exit(f"{len(journal)} élément(s) sensible(s) : ne publie pas ce fichier.")
        print("Rien de sensible détecté.")
        return

    args.sortie.parent.mkdir(parents=True, exist_ok=True)
    args.sortie.write_text(json.dumps(propre, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(journal)} élément(s) retiré(s). Copie publiable : {args.sortie}")
    print("Relis-la une fois : le script ne reconnaît pas les noms de personnes.")


if __name__ == "__main__":
    main()
