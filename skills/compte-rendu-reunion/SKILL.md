---
name: compte-rendu-reunion
description: Transformer des notes brutes ou une transcription de réunion en compte rendu structuré avec décisions et tableau d'actions. À utiliser quand l'utilisateur fournit des notes de réunion ou demande un CR, un compte rendu ou un récapitulatif de réunion.
---

# Compte rendu de réunion

1. Identifie : objet, date, participants (et absents si mentionnés), ordre du jour.
2. Pour chaque sujet : contexte en 1 à 2 phrases, points clés, **décision** s'il y en a une.
3. Extrais **toutes** les actions : qui, quoi, pour quand. Si le responsable ou l'échéance
   manque, écris « à définir » ; n'invente jamais.
4. Signale séparément les désaccords non tranchés et les questions ouvertes.
5. Reste factuel : pas d'interprétation, pas de jugement, pas de citation nominative de propos
   sensibles.

## Format

```markdown
# Compte rendu — <objet> — <date>
**Participants** : … | **Absents** : …

## Décisions
- …

## Points abordés
### <sujet>
…

## Actions
| # | Action | Responsable | Échéance |
|---|---|---|---|

## Points ouverts
- …

**Prochaine réunion** : …
```

Termine en listant ce qui était ambigu dans les notes et mérite une vérification.

## Pour une base de connaissances NKM

Si le compte rendu doit entrer dans une base de connaissances NKM (présence de `INDEX.md` et
`gabarits/entree-compte-rendu.md` dans le dépôt, ou demande de l'utilisateur), produis-le **au
format du gabarit d'entrée** plutôt qu'au format ci-dessus :

- en-tête YAML `type: source`, `sous_type: compte-rendu`, date, participants, projet, tags du
  vocabulaire, `confidentialite` ;
- rubriques **Décisions** (avec « Raison : »), **Retours d'expérience**, **Définitions**,
  **Procédures**, **Actions** (responsable — action — échéance) et **Discussion (non extraite)** ;
- une puce = une idée.

Propose ensuite d'enchaîner avec le skill `nkm-ingerer` pour découper le compte rendu en notes
unitaires et ouvrir la merge request de validation.
