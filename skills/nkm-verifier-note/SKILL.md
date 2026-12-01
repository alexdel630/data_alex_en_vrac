---
name: nkm-verifier-note
description: Contrôler la qualité d'une ou plusieurs notes d'une base de connaissances NKM avant validation (une idée par note, titre affirmatif, en-tête complet, sources fidèles, tags du vocabulaire, liens, absence de secrets et de données personnelles, contenu IA relu). À utiliser quand l'utilisateur relit une merge request d'ingestion ou demande si une note est prête à être validée.
---

# Vérifier une note NKM

## 1. Contrôles automatiques

Lance `python outils/lint_base.py .` à la racine de la base et rapporte les erreurs et alertes
concernant les notes vérifiées.

## 2. Contrôles de fond (que le linter ne voit pas)

Pour chaque note, vérifie et note ✅ / ❌ :

| # | Règle | Question à se poser |
|---|---|---|
| 1 | Tri à l'entrée | Est-ce une connaissance réutilisable, ou une information éphémère (action, discussion) qui n'a rien à faire là ? |
| 2 | Une idée par note | Le corps traite-t-il un seul sujet ? Le titre affirme-t-il quelque chose de précis ? |
| 3 | En-tête juste | Type cohérent avec le contenu ? Date = date du fait ? Durée de revue adaptée ? Confidentialité suffisante ? |
| 4 | Fidélité à la source | **Ouvre la source** : chaque affirmation de la note y figure-t-elle, sans ajout ni changement de sens ? Les valeurs numériques et les noms sont-ils exacts ? |
| 5 | Source unique de vérité | Existe-t-il déjà une note équivalente ou contradictoire (recherche par mots-clés et tags) ? |
| 6 | Contenu IA | Si `genere_par_ia: oui`, a-t-il été relu ? `valide_par` est-il renseigné avant le passage en `valide` ? |
| 7 | Sécurité | Aucun secret, aucune donnée personnelle sensible, aucun contenu au-dessus du niveau de confidentialité déclaré ? |
| 8 | Liens | La note est-elle reliée (index du thème, notes voisines) ? |

## 3. Verdict

Pour chaque note : **prête à valider**, **à corriger** (avec la correction proposée, en citant le
passage de la source) ou **à retirer** (avec la raison). Ne modifie pas toi-même `statut` ni
`valide_par` : c'est la décision du relecteur humain. Propose les corrections sous forme de diff si
l'utilisateur le souhaite.
