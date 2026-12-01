# Skills pour assistants IA

Compétences prêtes à installer dans un assistant compatible avec le format **Agent Skills**
(un dossier par skill, contenant un fichier `SKILL.md`). Explications complètes dans le tuto
[11 — Les skills](../tutos/ia/11-skills.md).

| Skill | Quand l'utiliser |
|---|---|
| [`grill-me`](grill-me/SKILL.md) | Se faire challenger sur un plan, une question à la fois, jusqu'à ce que tout soit clair. |
| [`compte-rendu-reunion`](compte-rendu-reunion/SKILL.md) | Notes brutes → compte rendu avec décisions et actions. |
| [`revue-de-code`](revue-de-code/SKILL.md) | Revue priorisée d'un diff ou d'une branche. |
| [`message-de-commit`](message-de-commit/SKILL.md) | Message de commit clair à partir des changements indexés. |
| [`ecrire-des-tests`](ecrire-des-tests/SKILL.md) | Tests utiles, cas limites, non-régression. |
| [`redaction-specs`](redaction-specs/SKILL.md) | Cahier des charges et exigences testables. |
| [`analyse-de-risques`](analyse-de-risques/SKILL.md) | Registre des risques coté P × I avec plan d'action. |
| [`gestion-de-configuration-gitlab-dvc`](gestion-de-configuration-gitlab-dvc/SKILL.md) | Gestion de configuration avec GitLab, Git et DVC : baselines, MR, CI, audit. |
| [`nkm-initialiser-base`](nkm-initialiser-base/SKILL.md) | Créer une base de connaissances NKM dans un dépôt privé à partir du gabarit. |
| [`nkm-ingerer`](nkm-ingerer/SKILL.md) | Enregistrer une source, la découper en notes unitaires, ouvrir la merge request de validation. |
| [`nkm-interroger`](nkm-interroger/SKILL.md) | Répondre à partir de la base en citant les notes. |
| [`nkm-verifier-note`](nkm-verifier-note/SKILL.md) | Contrôler une note avant validation. |
| [`nkm-revue`](nkm-revue/SKILL.md) | Rapport de revue mensuel de la base. |

Les skills `nkm-*` s'utilisent avec le gabarit [`modeles/base-de-connaissances`](../modeles/base-de-connaissances/README.md) et le [tuto 12](../tutos/ia/12-neural-knowledge-management.md).

## Installation

Copiez le **dossier** du skill (pas seulement le fichier) dans le répertoire de skills de votre
outil. Exemple avec Claude Code :

- pour tous vos projets : `~/.claude/skills/<nom-du-skill>/SKILL.md` ;
- pour un seul projet (partagé avec l'équipe via Git) : `.claude/skills/<nom-du-skill>/SKILL.md`.

Les autres assistants compatibles ont leur propre emplacement : voir leur documentation.

```bash
cp -r skills/grill-me ~/.claude/skills/
```

Le skill se déclenche ensuite automatiquement quand votre demande correspond à sa description,
ou à la demande (par exemple `/grill-me` dans Claude Code).

## Crédits

L'idée du skill « grill me » a été popularisée par Matt Pocock. La version de ce dépôt est une
réécriture originale en français.
