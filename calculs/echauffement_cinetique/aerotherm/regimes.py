"""Disjonction de cas par régime de vol et niveau de confiance associé."""

# (borne inférieure de Mach, nom, niveau, commentaire)
REGIMES = [
    (0.0, "subsonique", "ok", "Échauffement cinétique faible ; convection forcée classique."),
    (0.8, "transsonique", "attention", "Chocs instables : incertitude accrue sur les flux."),
    (1.2, "supersonique", "ok", "Domaine nominal des corrélations (Eckert, Fay-Riddell)."),
    (5.0, "hypersonique bas", "attention", "Début des effets de gaz réel : incertitude accrue."),
    (6.0, "hypersonique", "hors validite", "Hors validité : pas de dissociation ni d'ablation modélisées."),
]


def regime(mach):
    """Renvoie (nom, niveau, commentaire) du régime correspondant au Mach."""
    choisi = REGIMES[0]
    for borne, *reste in REGIMES:
        if mach >= borne:
            choisi = (borne, *reste)
    return choisi[1], choisi[2], choisi[3]
