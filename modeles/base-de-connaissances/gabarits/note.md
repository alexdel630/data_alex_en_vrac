---
id: sujet-court-en-kebab-case          # = nom du fichier sans .md, unique dans la base
titre: <Une phrase qui affirme quelque chose>
type: decision                          # decision | rex | definition | procedure | reference
statut: brouillon                       # brouillon | valide | obsolete
date: AAAA-MM-JJ                        # date du fait ou de la décision
auteur: Personne A
sources: ["[[AAAA-MM-JJ-cr-sujet-court]]"]   # au moins une source : [[id]] ou URL
tags: [projet]                          # uniquement des tags de vocabulaire.yml
revue: AAAA-MM-JJ                       # prochaine date de revue (décision : +1 an, rex : +2 ans…)
confidentialite: interne                # public | interne | restreint
genere_par_ia: oui                      # oui si rédigée ou découpée par l'IA
# valide_par: Personne B               # obligatoire pour passer en « valide » si genere_par_ia: oui
# remplace: "[[ancienne-note]]"        # si cette note remplace une note devenue obsolète
# remplace_par: "[[nouvelle-note]]"    # obligatoire si statut: obsolete
---

<!-- Une seule idée. Contexte en 1-2 phrases, puis l'énoncé, puis la justification. ≤ 300 mots. -->

**Contexte** : …

**Énoncé** : …

**Justification / preuve** : … (voir [[AAAA-MM-JJ-cr-sujet-court]])

**Liens** : [[note-liee]]
