---
name: nkm-interroger
description: Répondre à une question à partir d'une base de connaissances NKM en naviguant dans ses index, ses notes et leurs liens, en citant les notes utilisées et en signalant brouillons, notes obsolètes et absence d'information. À utiliser quand l'utilisateur pose une question sur le contenu de la base de connaissances (« qu'avait-on décidé sur… », « pourquoi… », « quelle valeur… »).
---

# Interroger la base NKM

Tu réponds **uniquement à partir de la base**. Ce que tu sais par ailleurs peut aider à chercher,
pas à répondre : si tu l'utilises, présente-le séparément comme hors base.

## Recherche

1. Lis `INDEX.md`, puis la ou les pages `index/<thème>.md` pertinentes.
2. Cherche dans `notes/` et `sources/` les mots-clés de la question **et leurs variantes**
   (synonymes, sigles et forme développée, singulier/pluriel, français/anglais).
   Filtre par tags si la question porte sur un domaine.
3. Lis les notes candidates, puis **suis leurs liens** : `sources`, `remplace`, `remplace_par`,
   liens `[[...]]` du corps.
4. Si une note est `obsolete`, suis `remplace_par` jusqu'à la note en vigueur.
5. Remonte à la **source** quand il faut le contexte ou une preuve (qui, quand, pourquoi).

## Réponse

- **Réponse directe** en premier, en 1 à 3 phrases.
- **Citations** : chaque affirmation renvoie à sa note, `[[id-de-la-note]]`, avec sa date.
- **Statut** : signale toute note `brouillon` (« non encore validée ») et toute note dont la date
  de revue est dépassée (« peut être périmée, revue prévue le … »).
- **Contradictions** : si deux notes en vigueur se contredisent, présente les deux et
  recommande de les arbitrer (et de lancer `nkm-ingerer` ou `nkm-revue`).
- **Absence** : si la base ne contient pas la réponse, dis-le clairement (« la base ne
  contient pas d'information sur … ») et indique ce qui s'en approche. N'invente rien.
- Termine par la liste des notes lues.

## Mesure (pour décider de l'étape 2 : recherche sémantique)

Si l'utilisateur le demande, note dans `outils/journal-questions.md` : date, question, trouvé
(oui/non/partiel), notes utilisées. `nkm-revue` en tire le taux d'échec.
