# `aerotherm` — modèle simplifié d'échauffement cinétique

Modèle Python de **dimensionnement** de la température de surface d'un corps en vol soumis à
l'échauffement aérodynamique, en **régime transitoire** (montée et descente en température), avec
sortie directe vers la **radiométrie infrarouge**.

Cours associé : [notes_de_cours.md](notes_de_cours.md).

## Ce que fait le modèle

```mermaid
flowchart LR
    T["Trajectoire CSV<br/>t, altitude, Mach"] --> A["Atmosphère US76<br/>(ambiance)"]
    A --> R{"Régime<br/>(disjonction)"}
    R --> C["Corrélations par zone<br/>h, T_aw"]
    B["Corps YAML<br/>zones, couches, ε"] --> C
    C --> P["Paroi 1D multicouche<br/>Euler implicite"]
    P --> S["T_s(t) par zone"]
    S --> L["Luminance de bande<br/>ε·∫B(λ,T)dλ"]
```

| Brique | Choix |
|---|---|
| Atmosphère | US Standard 1976 (bibliothèque `ambiance`), décalage de température optionnel |
| Air | Gaz parfait γ = 1,4, Sutherland, Pr = 0,71 |
| Point d'arrêt | Fay-Riddell (gaz parfait) sous Mach 5, Sutton-Graves au-delà (mode `auto`) |
| Plaque plane | Température de référence d'Eckert, laminaire/turbulent selon Re_x (option « tout turbulent ») |
| Paroi | Conduction 1D multicouche (volumes finis, Euler implicite) ; paroi mince à un nœud en option, avec contrôle de Biot |
| Bilan de surface | Convection h·(T_aw − T_s) − rayonnement εσ(T_s⁴ − T_env⁴) |
| Régimes | Subsonique, transsonique, supersonique, hypersonique bas, hypersonique : avertissement hors domaine nominal |

**Phase 2 (non implémentée)** : bords d'attaque en flèche, cônes (conditions derrière le choc
conique, facteur de Mangler), propriétés des matériaux variables avec la température, flux
solaire.

## Utilisation

```bash
pip install numpy scipy pyyaml ambiance matplotlib
cd calculs/echauffement_cinetique
python -m aerotherm exemples/trajectoire_type.csv exemples/corps_simple.yml --sortie resultats
```

Sorties : `temperatures.csv` (T_s, flux convectif et radiatif, h par zone et par pas de temps),
`temperatures.png`, `rapport.md` (température maximale, luminance maximale en bande
3,7-4,8 µm par défaut, avertissements). Option `--bande 8 12` pour le LWIR.

### Décrire un corps (`corps.yml`)

```yaml
zones:
  - nom: nez
    type: point_arret        # ou plaque_plane
    rayon: 0.05              # m (point_arret) ; x: 0.5 pour une plaque_plane
    emissivite: 0.4
    mince: false             # true = paroi isotherme à un nœud
    couches:                 # de l'extérieur vers l'intérieur
      - {materiau: titane, epaisseur: 0.003, noeuds: 6}
```

Matériaux disponibles (mini-base à propriétés constantes, [aerotherm/materiaux.yml](aerotherm/materiaux.yml)) :
aluminium, titane, acier_inox, composite, peinture.

## Exemple

Montée à Mach 3 et 20 km, croisière de 6 min, décélération et descente :

![Températures de surface](exemples/resultats/temperatures.png)

| Zone | T_s max | Commentaire |
|---|---|---|
| Nez (titane, R_n = 5 cm) | 325 °C | Juste sous T_0 ≈ 333 °C |
| Fuselage avant (alu 2 mm, peint) | 251 °C | Récupération turbulente, réduite par le rayonnement |
| Fuselage composite (x = 3 m) | 232 °C | Inertie thermique : montée et descente retardées |

## Vérification et validation

`python -m pytest -q` (14 tests) :

| Test | Ce qui est vérifié |
|---|---|
| Récupération / point d'arrêt adiabatiques | T_s → T_r (plaque) et T_s → T_0 (nez), à 0,5 K |
| Solution exacte à h imposé | Réponse exponentielle d'une paroi mince, à 0,2 K |
| Convergence | Ordre 1 en pas de temps et en maillage (Euler implicite) |
| Conservation de l'énergie | Énergie stockée = chaleur reçue, à 1 % |
| Descente | Refroidissement vers l'équilibre de la phase lente après décélération |
| Disjonction | Régimes et avertissements (Mach > 6, Biot > 0,1) |
| **Bibliothèque de référence `pygasflow`** | Fay-Riddell identique (1e-6), température de référence à 3 %, récupération identique |
| Cohérence | Fay-Riddell et Sutton-Graves à moins de ±50 % l'un de l'autre à Mach 5 |
| Plausibilité Concorde | Voir ci-dessous |

**Plausibilité Concorde** (Mach 2,02, 18 km, atmosphère standard) : le modèle donne un nez à
≈ 388 K (115 °C), juste sous la température totale de 393 K à cause du rayonnement. La valeur
souvent citée de 127 °C (400 K) est ≈ 12 K plus haute ; elle n'est pas associée à des conditions
de mesure précises (température réelle de l'atmosphère, point exact). L'écart est cohérent avec la
précision visée (±10 K) mais **ce cas n'est pas une validation** : une validation sur des cas
publiés et documentés (manuels Anderson ou Bertin, essais en soufflerie) reste **à faire**.

## Hypothèses et limites

- Air en gaz parfait : au-delà de Mach 6, résultats indicatifs seulement (avertissement émis).
- Conditions amont pour les plaques (pas de choc oblique local) : sous-estimation sur une ogive
  (≈ 15 % en turbulent) ; type « cône » prévu en phase 2.
- Transition laminaire/turbulent par un simple seuil de Re_x : principale source d'incertitude
  sur les surfaces latérales ; utiliser `tout_turbulent: true` pour une borne haute.
- Propriétés des matériaux constantes, face intérieure adiabatique (borne haute de T_s).
- Pas de flux solaire, pas d'effets d'incidence, pas d'interaction choc/couche limite.

## Références

Voir [notes_de_cours.md](notes_de_cours.md#pour-aller-plus-loin) : Eckert (1955),
Fay & Riddell (1958), Sutton & Graves (1971), Anderson, Bertin, Incropera ; bibliothèque de
référence [pygasflow](https://pygasflow.readthedocs.io/).
