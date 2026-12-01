---
name: nkm-revue
description: Produire le rapport de revue périodique d'une base de connaissances NKM - notes dont la date de revue est dépassée, notes orphelines ou trop longues, contradictions, brouillons en attente, statistiques et indicateurs pour décider d'ajouter une recherche sémantique. À utiliser pour la revue mensuelle de la base ou quand l'utilisateur demande l'état de santé de la base de connaissances.
---

# Revue périodique de la base NKM

## 1. Collecte

1. `python outils/lint_base.py .` : erreurs et alertes (revues dépassées, orphelines, notes longues).
2. Statistiques à partir des en-têtes : nombre de notes par type, par statut, par tag ;
   brouillons ouverts depuis plus de 30 jours ; ingestions du mois (sources ajoutées).
3. **Contradictions** : pour chaque tag, compare les notes `valide` de type `decision` et
   `reference` deux à deux sur les mêmes sujets ; liste celles qui semblent se contredire, avec
   les passages en cause.
4. **Indicateurs de l'étape 2** (recherche sémantique) :
   - nombre total de notes (seuil : ~2 000) ;
   - taux de questions non trouvées dans `outils/journal-questions.md` s'il existe (seuil : 20 %).

## 2. Rapport

Écris `revues/<AAAA-MM>.md` dans la base :

```markdown
# Revue de la base — <mois>
## Indicateurs
| Notes | Validées | Brouillons | Obsolètes | Sources | Taux d'échec des questions |
## À revoir (revue dépassée)
| Note | Type | Revue prévue | Proposition (confirmer / mettre à jour / rendre obsolète) |
## Contradictions possibles
## Notes orphelines
## Notes trop longues (à découper)
## Vocabulaire
(tags jamais utilisés, tags manquants souvent demandés)
## Recommandation sur l'étape 2 (recherche sémantique)
```

Pour chaque note à revoir, **propose** une action argumentée, mais ne modifie aucune note
validée sans accord.

## 3. Suite

Propose d'ouvrir une merge request `revue/<AAAA-MM>` contenant le rapport et, si l'utilisateur
les accepte, les mises à jour (nouvelles dates de revue, notes rendues obsolètes avec
`remplace_par`). Rappelle que `revue` est une date à repousser seulement après une vraie
vérification.
