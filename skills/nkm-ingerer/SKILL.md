---
name: nkm-ingerer
description: Ingérer une donnée dans une base de connaissances NKM - enregistrer la source (compte rendu, spec, rapport, document converti), la découper en notes unitaires (décisions, retours d'expérience, définitions, procédures, références) avec en-têtes complets, détecter doublons et contradictions, mettre à jour les index et ouvrir une merge request de validation. À utiliser quand l'utilisateur fournit un compte rendu, des notes ou un document à ajouter à la base de connaissances.
---

# Ingérer une donnée dans la base NKM

Principe : **l'utilisateur fournit une donnée structurée, tu la découpes, il valide.**
Tu travailles dans le dépôt de la base (repère `INDEX.md`, `vocabulaire.yml`, `outils/lint_base.py`).
Lis `README.md` et `gabarits/` de la base avant la première ingestion.

## 1. Contrôler l'entrée

- Compte rendu ou notes : l'entrée doit suivre `gabarits/entree-compte-rendu.md` (rubriques
  Décisions, Retours d'expérience, Définitions, Procédures, Actions, Discussion). Si elle est en
  vrac, **propose d'abord une version structurée** selon le gabarit et fais-la valider avant de
  découper. Ne devine pas silencieusement ce qui est une décision.
- Document (PDF, Word, PowerPoint…) : convertis-le en Markdown (`pandoc`, ou MarkItDown /
  Docling s'ils sont installés), nettoie (en-têtes et pieds de page répétés, césures, erreurs
  d'OCR, tableaux en Markdown), puis remplis `gabarits/entree-document.md` avec le champ
  `original` (chemin ou lien). Le fichier d'origine n'est pas copié dans la base.
- **Refuse** d'ingérer des secrets (mots de passe, tokens, clés) et signale les données
  personnelles sensibles : demande à l'utilisateur de les retirer.

## 2. Enregistrer la source

- `sources/<AAAA-MM-JJ>-<cr|doc>-<sujet-court>.md`, `type: source`, `statut: brouillon`.
- La source est conservée **entière** : c'est la preuve. Elle n'est pas soumise à la règle
  « une idée par note ».

## 3. Découper en notes unitaires

Pour chaque élément des rubriques extractibles :

| Rubrique | Type | Dossier |
|---|---|---|
| Décisions | `decision` | `notes/decisions/` |
| Retours d'expérience | `rex` | `notes/rex/` |
| Définitions | `definition` | `notes/definitions/` |
| Procédures | `procedure` | `notes/procedures/` |
| Valeurs, normes, paramètres de référence | `reference` | `notes/references/` |

Règles pour chaque note (gabarit `gabarits/note.md`) :
- **une seule idée**, 300 mots maximum ;
- **titre qui affirme** quelque chose (« Adopter gRPC pour l'API de contrôle »), jamais un titre
  vague (« Point API ») ;
- `id` = nom du fichier, en kebab-case, unique ;
- `sources: ["[[id-de-la-source]]"]`, `date` = date du fait, `statut: brouillon`,
  `genere_par_ia: oui`, `revue` = date + durée de revue du type (voir README de la base) ;
- tags **uniquement** dans `vocabulaire.yml` ; si un tag manque, propose-le dans la merge request
  au lieu de l'inventer ;
- n'ajoute **aucune information absente de la source**. Si un élément est ambigu, garde-le dans la
  source et liste-le dans « À vérifier ».

**Rubrique Actions** : ne crée pas de note. Liste les actions (responsable, action, échéance) dans
la merge request pour qu'elles soient reportées dans l'outil de suivi (issues GitLab, tableur
d'actions). Si l'utilisateur le demande et qu'un outil est disponible, crée les issues.

**Rubrique Discussion** : rien n'est extrait.

## 4. Doublons et contradictions

Avant d'écrire, cherche dans `notes/` (recherche de texte sur les mots-clés du titre, mêmes tags) :
- **doublon** (même idée) : ne crée pas de nouvelle note ; propose d'ajouter la nouvelle source à
  la note existante ;
- **contradiction ou évolution** (par exemple une décision qui change) : crée la nouvelle note avec
  `remplace: "[[ancienne]]"`, et propose de passer l'ancienne en `statut: obsolete` avec
  `remplace_par: "[[nouvelle]]"`. Signale-le en tête de la merge request.

## 5. Index

- Ajoute chaque note à la page `index/<thème>.md` de son tag principal (une ligne :
  `- [[id]] — résumé en une phrase (type, date)`).
- Mets à jour `INDEX.md` (dernières entrées, liste des sources).

## 6. Vérifier et proposer la validation

1. `python outils/lint_base.py .` : 0 erreur (corrige tes propres erreurs avant de continuer).
2. Branche `ingestion/<id-source>`, commit `Ingestion : <titre de la source>`.
3. Pousse et ouvre la merge request avec le modèle `Ingestion` :
   `git push -o merge_request.create -o merge_request.target=<branche principale> -o merge_request.title="Ingestion : <titre>" origin ingestion/<id-source>`
   (ou `glab mr create` si disponible). Remplis la description avec le modèle
   `.gitlab/merge_request_templates/Ingestion.md`.
4. Réponds avec : nombre de notes créées par type, doublons et contradictions, actions à
   reporter, points à vérifier, lien de la merge request.

## Interdits

- Pas de commit sur la branche principale, pas de `statut: valide` posé par toi : c'est le
  relecteur humain qui valide (avec `valide_par`).
- Pas d'invention, pas de reformulation qui change le sens d'une décision.
