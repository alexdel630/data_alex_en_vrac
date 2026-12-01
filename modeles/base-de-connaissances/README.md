# Gabarit de base de connaissances NKM

Base de connaissances d'équipe en Markdown, entretenue et interrogée par un assistant IA.
Méthode complète : [tuto 12 — Neural Knowledge Management](../../tutos/ia/12-neural-knowledge-management.md).
Skills associés : [`skills/nkm-*`](../../skills/README.md).

> **Ce dossier est un gabarit vide.** La base réelle se crée dans un **dépôt privé** (par exemple
> sur un GitLab interne) avec le skill `nkm-initialiser-base`. Ne jamais mettre de contenu réel
> dans un dépôt public.

## Arborescence

```
INDEX.md                 point d'entrée (cartes de contenu, dernières entrées, sources)
vocabulaire.yml          tags autorisés
sources/                 documents complets : comptes rendus, specs, rapports (type: source)
notes/
  decisions/             une décision par note
  rex/                   un retour d'expérience par note
  definitions/           un terme par note
  procedures/            une procédure par note
  references/            un fait de référence par note (valeur, norme, paramètre)
index/                   une carte de contenu par thème
gabarits/                gabarits d'entrée (compte rendu, document) et de note
outils/lint_base.py      linter (CI et local)
.gitlab-ci.yml           CI : linter sur chaque merge request + revue mensuelle
.gitlab/merge_request_templates/Ingestion.md
```

## Cycle de vie

1. **Tu** remplis un gabarit d'entrée (`gabarits/entree-compte-rendu.md` ou `entree-document.md`).
2. **L'IA** (`nkm-ingerer`) enregistre la source, découpe en notes unitaires `brouillon`, met les
   index à jour, signale doublons et contradictions, puis pousse une branche et ouvre une
   merge request.
3. **Tu** relis la merge request, corriges, renseignes `valide_par` et `statut: valide`, puis
   fusionnes. La CI bloque toute note non conforme.
4. **L'IA** (`nkm-interroger`) répond aux questions en citant les notes.
5. **Chaque mois**, `nkm-revue` (ou le pipeline planifié) liste les notes à revoir.

## Linter

```bash
pip install pyyaml
python outils/lint_base.py .
```

Erreurs bloquantes : en-tête absent ou invalide, champ obligatoire manquant, type/statut inconnu,
tag hors vocabulaire, note sans source, lien cassé, note obsolète sans remplaçante, contenu IA
validé sans `valide_par`, secret détecté. Alertes : revue dépassée, note orpheline, note de plus
de 300 mots.
