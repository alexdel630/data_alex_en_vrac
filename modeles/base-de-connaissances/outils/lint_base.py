"""Linter de la base de connaissances NKM.

Vérifie les en-têtes, les liens, les tags, les sources, les statuts, les dates de revue et
l'absence de secrets. Code de sortie 1 s'il y a au moins une erreur (utilisable en CI).

Usage : python outils/lint_base.py [racine_de_la_base] [--aujourdhui AAAA-MM-JJ]
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import yaml

TYPES_NOTES = {"decision", "rex", "definition", "procedure", "reference"}
TYPES = TYPES_NOTES | {"source"}
STATUTS = {"brouillon", "valide", "obsolete"}
CONFIDENTIALITE = {"public", "interne", "restreint"}
COMMUNS = ["id", "titre", "type", "statut", "date", "auteur", "tags", "confidentialite", "genere_par_ia"]
PAR_TYPE = {"source": ["sous_type"], **{t: ["sources", "revue"] for t in TYPES_NOTES}}
DOSSIERS_IGNORES = {"gabarits", "outils", "revues", ".git", ".gitlab"}
MOTS_MAX = 300
LIEN = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
SECRETS = [
    (re.compile(r"(?i)(password|mot[_ ]de[_ ]passe|passwd|secret|api[_-]?key|token)\s*[:=]\s*\S{6,}"), "identifiant en clair"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}"), "token GitHub"),
    (re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}"), "token GitLab"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), "clé d'API"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "clé AWS"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "clé privée"),
]


def lire_note(chemin):
    texte = chemin.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", texte, re.S)
    if not m:
        return None, texte
    try:
        return yaml.safe_load(m.group(1)) or {}, m.group(2)
    except (yaml.YAMLError, ValueError) as e:   # ValueError : date impossible (2026-13-45)
        return {"__erreur_yaml__": str(e) or type(e).__name__}, m.group(2)


def en_date(valeur):
    if isinstance(valeur, dt.date):
        return valeur
    try:
        return dt.date.fromisoformat(str(valeur))
    except ValueError:
        return None


def liens(valeur):
    """Extrait les identifiants [[x]] d'un champ (texte ou liste)."""
    if valeur is None:
        return []
    elements = valeur if isinstance(valeur, list) else [valeur]
    return [m for e in elements for m in LIEN.findall(str(e))]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("racine", nargs="?", default=".")
    p.add_argument("--aujourdhui", default=dt.date.today().isoformat())
    a = p.parse_args()
    racine, aujourdhui = Path(a.racine), dt.date.fromisoformat(a.aujourdhui)

    vocab_fichier = racine / "vocabulaire.yml"
    vocab = set(yaml.safe_load(vocab_fichier.read_text(encoding="utf-8"))["tags"]) if vocab_fichier.exists() else None

    fichiers = [f for f in racine.rglob("*.md")
                if not DOSSIERS_IGNORES & set(f.relative_to(racine).parts)
                and f.parent != racine and f.parent.name != "index"]
    erreurs, alertes, notes = [], [], {}

    def err(f, msg): erreurs.append(f"{f.relative_to(racine)} : {msg}")
    def alerte(f, msg): alertes.append(f"{f.relative_to(racine)} : {msg}")

    for f in fichiers:
        meta, corps = lire_note(f)
        if meta is None:
            err(f, "en-tête YAML absent"); continue
        if "__erreur_yaml__" in meta:
            err(f, f"en-tête YAML invalide ({meta['__erreur_yaml__'].splitlines()[0]})"); continue
        if meta.get("id") in notes:
            err(f, f"identifiant en double : {meta.get('id')}")
        notes[meta.get("id")] = (f, meta, corps)

    for ident, (f, meta, corps) in notes.items():
        t = meta.get("type")
        for champ in COMMUNS + PAR_TYPE.get(t, []):
            if meta.get(champ) in (None, "", []):
                err(f, f"champ obligatoire manquant : {champ}")
        if ident != f.stem:
            err(f, f"id « {ident} » différent du nom de fichier « {f.stem} »")
        if t not in TYPES:
            err(f, f"type inconnu : {t}")
        if meta.get("statut") not in STATUTS:
            err(f, f"statut inconnu : {meta.get('statut')}")
        if meta.get("confidentialite") not in CONFIDENTIALITE:
            err(f, f"confidentialité inconnue : {meta.get('confidentialite')}")
        if meta.get("genere_par_ia") not in ("oui", "non"):
            err(f, "genere_par_ia doit valoir « oui » ou « non »")
        if en_date(meta.get("date")) is None:
            err(f, "date invalide (format AAAA-MM-JJ)")
        if vocab is not None:
            for tag in meta.get("tags") or []:
                if tag not in vocab:
                    err(f, f"tag hors vocabulaire : {tag}")

        if t in TYPES_NOTES:
            if not liens(meta.get("sources")) and not any(str(s).startswith("http") for s in meta.get("sources") or []):
                err(f, "aucune source exploitable ([[id-source]] ou URL)")
            revue = en_date(meta.get("revue"))
            if revue is None:
                err(f, "date de revue invalide")
            elif revue < aujourdhui and meta.get("statut") != "obsolete":
                alerte(f, f"date de revue dépassée ({revue})")
            mots = len(corps.split())
            if mots > MOTS_MAX:
                alerte(f, f"{mots} mots : plusieurs idées ? (une idée par note, ≤ {MOTS_MAX} mots conseillés)")

        if meta.get("statut") == "obsolete" and not liens(meta.get("remplace_par")):
            err(f, "note obsolète sans remplace_par: [[nouvelle-note]]")
        if meta.get("statut") == "valide" and meta.get("genere_par_ia") == "oui" and not meta.get("valide_par"):
            err(f, "contenu généré par IA passé en « valide » sans valide_par")

        for champ in ("sources", "remplace", "remplace_par"):
            for cible in liens(meta.get(champ)):
                if cible not in notes:
                    err(f, f"lien cassé dans {champ} : [[{cible}]]")
        for cible in LIEN.findall(corps):
            if cible not in notes:
                err(f, f"lien cassé : [[{cible}]]")

        texte = f.read_text(encoding="utf-8")
        for motif, nom in SECRETS:
            if motif.search(texte):
                err(f, f"secret potentiel détecté ({nom}) : à retirer et à révoquer")

    cibles = {c for _, (f, meta, corps) in notes.items() for c in LIEN.findall(corps) + liens(meta.get("sources"))}
    index_txt = " ".join(p.read_text(encoding="utf-8") for p in [racine / "INDEX.md", *(racine / "index").glob("*.md")] if p.exists())
    for ident, (f, meta, _) in notes.items():
        if meta.get("type") in TYPES_NOTES and ident not in cibles and f"[[{ident}]]" not in index_txt:
            alerte(f, "note orpheline : aucun lien ni entrée d'index ne pointe vers elle")

    print(f"{len(notes)} notes analysées — {len(erreurs)} erreur(s), {len(alertes)} alerte(s)")
    for e in erreurs:
        print(f"ERREUR  {e}")
    for x in alertes:
        print(f"ALERTE  {x}")
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
