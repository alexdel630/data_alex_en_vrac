---
name: nkm-initialiser-base
description: Créer une nouvelle base de connaissances NKM (Neural Knowledge Management) dans un dépôt Git privé à partir du gabarit (arborescence, INDEX, vocabulaire de tags, gabarits, linter, CI GitLab). À utiliser quand l'utilisateur veut démarrer ou installer une base de connaissances d'équipe gérée avec l'IA.
---

# Initialiser une base de connaissances NKM

Le gabarit de référence est le dossier `modeles/base-de-connaissances/` du dépôt
`alexdel630/data_alex_en_vrac` (public). La base réelle va dans un **dépôt privé séparé**.

## Étapes

1. **Vérifie la cible** : chemin local du dépôt privé (déjà cloné, vide ou presque) et son
   remote (`git remote -v`). Si le remote est public (github.com sans indication de
   confidentialité, dépôt public connu), **arrête-toi** et demande confirmation : une base réelle
   ne doit jamais être publique.
2. **Copie le gabarit** : tout le contenu de `modeles/base-de-connaissances/`, y compris les
   fichiers cachés (`.gitlab-ci.yml`, `.gitlab/`, `.gitignore`). Si le gabarit n'est pas disponible
   en local, clone le dépôt public dans un dossier temporaire et copie depuis là.
3. **Personnalise avec l'utilisateur**, une question à la fois, avec une proposition par défaut :
   - le **vocabulaire de tags** (`vocabulaire.yml`) : partir du gabarit, retirer ce qui ne sert pas,
     ajouter les domaines de l'équipe ; 15 à 30 tags, sans synonymes ;
   - les **thèmes d'index** (`index/*.md`) : un par grand domaine, référencés dans `INDEX.md` ;
   - le **niveau de confidentialité par défaut** (`interne` en général) ;
   - les **durées de revue** par type (défaut : décision 1 an, référence 1 an, procédure 6 mois,
     rex 2 ans, définition 2 ans).
4. **Vérifie** : `pip install pyyaml` si besoin, puis `python outils/lint_base.py .` doit afficher
   0 erreur.
5. **Committe** sur une branche `initialisation`, pousse, et propose la merge request
   (avec GitLab : `git push -o merge_request.create -o merge_request.target=<branche principale> origin initialisation`).
6. **Rappelle les réglages à faire dans l'interface GitLab**, que tu ne peux pas faire toi-même :
   branche principale protégée (merge obligatoire), pipeline obligatoire avant fusion,
   approbation d'au moins un relecteur, pipeline planifié mensuel avec `REVUE_MENSUELLE=1`.

## Interdits

- Ne mets aucun contenu réel dans le gabarit public.
- Ne pousse pas directement sur la branche principale.
- Ne crée pas de tags hors `vocabulaire.yml` : le vocabulaire se modifie par merge request.
