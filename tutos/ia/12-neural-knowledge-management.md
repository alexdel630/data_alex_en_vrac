# 12 — Neural Knowledge Management : une base de connaissances entretenue par l'IA

## Objectif

Mettre en place une **base de connaissances d'équipe** que l'IA alimente, organise et interroge,
sans tomber dans le piège du *garbage in, garbage out* : des réponses fausses mais convaincantes
tirées d'une base de mauvaise qualité.

**Prérequis** : [04 — Coder avec un assistant IA](04-coder-avec-un-assistant-ia.md),
[11 — Les skills](11-skills.md), notions de Git et de merge request
([tuto Git](../logiciel/01-git-et-github.md)).

**Livrables associés** :
- gabarit de base : [`modeles/base-de-connaissances/`](../../modeles/base-de-connaissances/README.md) ;
- skills : [`skills/nkm-*`](../../skills/README.md).

## 1. Ce qu'on entend par NKM

« Neural Knowledge Management » n'est pas un terme standardisé. Ici, il désigne la **gestion de
connaissances assistée par IA** : capture, structuration, liaison, validation et interrogation en
langage naturel, avec un assistant IA (agent de code comme Claude Code) qui fait le travail
répétitif et un humain qui garde la main sur ce qui est vrai.

## 2. Les choix structurants

Décisions prises lors d'une séance « grill me » (voir [tuto 11](11-skills.md)) :

| # | Décision | Pourquoi |
|---|---|---|
| D1 | Base **personnelle et d'équipe** sur des connaissances **techniques et projet** | Le besoin réel : retrouver décisions, retours d'expérience, références |
| D2 | **Markdown dans un dépôt Git** | Lisible sans outil, durable, versionné, auditable, directement exploitable par un agent |
| D3 | **6 règles de qualité** des données, vérifiées par un linter et une revue | C'est la parade au *garbage in, garbage out* |
| D4 | Les documents multi-sujets (compte rendu, spec, rapport) sont des **sources** conservées entières ; on en **extrait** des notes unitaires | Preuve conservée + réponses précises |
| D5 | **Tu fournis une donnée structurée** (gabarit), **l'IA découpe**, **tu valides** | L'humain apporte le sens, l'IA fait le découpage fastidieux |
| D6 | **Validation par lot via merge request** | Un document = une décision de validation, tracée |
| D7 | **Recherche par l'agent** dans des fichiers indexés ; recherche sémantique en étape 2 seulement | Aucune infrastructure à petite échelle, réponses traçables |
| D8 | Méthode publique, **contenu réel dans un dépôt privé** (GitLab interne) | Ne jamais exposer de connaissances confidentielles |

## 3. Architecture

```mermaid
flowchart LR
    U[Toi] -- "donnée structurée<br/>(gabarit)" --> I["nkm-ingerer"]
    I --> S["sources/<br/>documents entiers"]
    I --> N["notes/<br/>une idée par note"]
    I --> X["INDEX.md + index/<br/>cartes de contenu"]
    I -- "branche + merge request" --> MR{Relecture<br/>humaine}
    MR -- "fusion = validé" --> B[(Base validée<br/>dépôt Git privé)]
    CI["CI : lint_base.py"] -. bloque si non conforme .-> MR
    Q[Question] --> R["nkm-interroger"] --> B
    R -- "réponse + citations" --> U
    RV["nkm-revue<br/>(mensuelle)"] --> B
```

### Arborescence de la base

```
INDEX.md            point d'entrée
vocabulaire.yml     tags autorisés
sources/            comptes rendus, specs, rapports (entiers)
notes/decisions/    notes/rex/    notes/definitions/    notes/procedures/    notes/references/
index/              une carte de contenu par thème
gabarits/           gabarits d'entrée et de note
outils/lint_base.py
.gitlab-ci.yml
```

## 4. Préparer la donnée : les 6 règles anti « garbage in »

| # | Règle | Ce qu'elle évite |
|---|---|---|
| 1 | **Tri à l'entrée** : seulement de la connaissance réutilisable et sourcée, rangée dans un type (décision, retour d'expérience, définition, procédure, référence) | Le bruit |
| 2 | **Une idée par note**, ≤ 300 mots, **titre qui affirme** (« Adopter gRPC pour l'API de contrôle », pas « Point API ») | Les notes fourre-tout mal résumées par l'IA |
| 3 | **En-tête obligatoire** : type, date, auteur, **sources**, **statut**, **date de revue**, **confidentialité**, tags du vocabulaire | Les informations périmées ou sans origine |
| 4 | **Conversion propre** des documents (Pandoc, MarkItDown, Docling) + nettoyage, lien vers l'original | Le texte cassé mal interprété |
| 5 | **Une seule source de vérité** : doublons fusionnés, évolutions tracées par `remplace` / `remplace_par` | Les réponses contradictoires |
| 6 | **Contenu IA marqué** (`genere_par_ia: oui`) et validé par un humain (`valide_par`) ; **aucun secret** | La boucle où l'IA se cite elle-même, les fuites |

### L'en-tête d'une note

```yaml
---
id: adopter-grpc-api-controle
titre: Adopter gRPC pour l'API de contrôle de la simulation
type: decision                 # decision | rex | definition | procedure | reference
statut: brouillon              # brouillon | valide | obsolete
date: 2026-12-01
auteur: Personne A
sources: ["[[2026-12-01-cr-api-simulation]]"]
tags: [simulation, architecture]
revue: 2027-12-01
confidentialite: interne       # public | interne | restreint
genere_par_ia: oui
# valide_par: Personne B
# remplace: "[[ancienne-note]]"
---
```

## 5. Le cas des documents multi-sujets (comptes rendus, specs, rapports)

Un compte rendu mélange plusieurs sujets : il ne peut pas respecter « une idée par note ». On le
traite en **deux niveaux** :

| Niveau | Contenu | Règle |
|---|---|---|
| **Source** | Le document complet, daté | `type: source`, conservé tel quel : c'est la preuve |
| **Notes extraites** | Chaque décision, retour d'expérience, définition, procédure, référence | Notes unitaires, avec `sources: [[id-de-la-source]]` |
| **Actions** | Qui fait quoi pour quand | **Hors base** : outil de suivi (issues GitLab, tableur d'actions), car une action a un cycle de vie et n'est pas une connaissance durable |

Quand on demande « pourquoi a-t-on choisi gRPC ? », l'IA trouve la **note de décision** (courte,
précise) et **cite le compte rendu** comme preuve. Si la décision change, on rend obsolète cette
seule note, sans toucher à l'historique.

## 6. La répartition des rôles : structurer, découper, valider

Le meilleur levier de qualité est **ce que tu donnes en entrée**. Tu remplis un **gabarit** dont
chaque rubrique correspond à un type de note ; l'IA n'a plus à deviner :

```markdown
---
id: 2026-12-01-cr-api-simulation
titre: Compte rendu — API de la simulation — 2026-12-01
type: source
sous_type: compte-rendu
statut: brouillon
date: 2026-12-01
auteur: Personne A
participants: [Personne A, Personne B]
tags: [simulation]
confidentialite: interne
genere_par_ia: non
---
## Décisions
- Adopter gRPC pour l'API de contrôle. Raison : typage, clients Python/C++ générés.
## Retours d'expérience
- Steam renvoie une erreur 429 après quelques requêtes rapprochées → espacer les requêtes.
## Définitions
- NKM : gestion de connaissances assistée par IA.
## Actions
- Personne B — prototype gRPC — 2027-01-15
## Discussion (non extraite)
- …
```

| Qui | Fait quoi |
|---|---|
| **Toi** | Remplis le gabarit (ou demande au skill `compte-rendu-reunion` de le produire à partir de tes notes) |
| **IA** (`nkm-ingerer`) | Enregistre la source, découpe en notes `brouillon`, détecte doublons et contradictions, met à jour les index, ouvre la merge request |
| **Toi** | Relis la merge request (aidé de `nkm-verifier-note`), corriges, renseignes `valide_par`, passes en `valide`, fusionnes |

## 7. Valider par merge request

- Une ingestion = une branche `ingestion/<id-source>` = une merge request, avec le modèle
  `Ingestion` (notes créées, doublons, contradictions, actions, cases à cocher).
- La **CI** lance `outils/lint_base.py` : en-têtes, types, statuts, tags, sources, liens cassés,
  notes obsolètes sans remplaçante, contenu IA validé sans relecteur, **secrets** → bloquant.
- Réglages GitLab à faire une fois : branche principale protégée, pipeline obligatoire avant
  fusion, au moins une approbation.

Avec GitLab, l'agent peut créer la merge request en poussant, sans outil supplémentaire :

```bash
git push -o merge_request.create -o merge_request.target=main \
  -o merge_request.title="Ingestion : CR API 2026-12-01" origin ingestion/2026-12-01-cr-api-simulation
```

## 8. Interroger la base

`nkm-interroger` :
1. part de `INDEX.md` et des cartes de contenu du thème ;
2. cherche les mots-clés et leurs variantes (sigles, synonymes, français/anglais), filtre par tags ;
3. suit les liens (`sources`, `remplace_par`, `[[...]]`) jusqu'aux notes en vigueur ;
4. répond **en citant** les notes, signale les brouillons et les revues dépassées, et dit clairement
   quand la base ne sait pas.

### Quand passer à la recherche sémantique (étape 2)

Ajouter des embeddings et un index vectoriel local (SQLite, Chroma…), éventuellement exposé par un
serveur MCP ([tuto 09](09-mcp-model-context-protocol.md)), seulement si l'un des seuils est atteint :
- **plus d'environ 2 000 notes** ;
- **plus de 20 % de questions** dont la bonne note n'est pas trouvée (mesuré dans
  `outils/journal-questions.md`).

Même alors, garder les index et les en-têtes : la recherche sémantique s'ajoute, elle ne remplace
pas la structure.

## 9. Entretenir la base

Chaque mois, `nkm-revue` (ou le pipeline planifié `REVUE_MENSUELLE=1`) produit un rapport :
revues dépassées, contradictions possibles, notes orphelines ou trop longues, brouillons en
attente, vocabulaire, indicateurs de l'étape 2. Chaque note à revoir reçoit une proposition :
confirmer (nouvelle date de revue), mettre à jour, ou rendre obsolète.

## 10. Démarrer en 30 minutes

1. Créer un **dépôt privé** vide sur le GitLab interne et le cloner.
2. Installer les skills `nkm-*` (copier les dossiers dans `~/.claude/skills/` ou `.claude/skills/`).
3. Lancer `nkm-initialiser-base` dans le dépôt : il copie le gabarit et adapte le vocabulaire.
4. Faire les réglages GitLab (branche protégée, pipeline obligatoire, approbation).
5. Ingérer un premier compte rendu avec `nkm-ingerer`, relire et fusionner la merge request.
6. Poser une première question avec `nkm-interroger`.

## Pièges courants

| Piège | Parade |
|---|---|
| Tout ingérer « au cas où » | Règle 1 : tri à l'entrée, rubrique Discussion non extraite |
| Laisser l'IA valider ses propres notes | `valide_par` obligatoire, validation humaine en merge request |
| Tags qui prolifèrent (« IR », « infrarouge », « infra-rouge ») | Vocabulaire contrôlé, modifié par merge request |
| Base qui vieillit sans qu'on le voie | Date de revue obligatoire + revue mensuelle |
| Contenu confidentiel dans un dépôt public | Méthode publique, base privée (D8), linter de secrets |
| Croire qu'une base vectorielle résoudra le désordre | La structure d'abord ; la recherche sémantique ne corrige pas des notes mal écrites |

## Checklist

- [ ] Dépôt privé créé, gabarit installé, linter à 0 erreur.
- [ ] Branche principale protégée, pipeline et approbation obligatoires.
- [ ] Vocabulaire de tags adapté à l'équipe.
- [ ] Gabarits d'entrée connus de l'équipe.
- [ ] Première ingestion validée par merge request.
- [ ] Revue mensuelle planifiée.
