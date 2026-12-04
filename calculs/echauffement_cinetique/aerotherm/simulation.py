"""Boucle temporelle : trajectoire -> conditions amont -> flux par zone -> température de paroi."""
import csv
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

from . import air, correlations
from .atmosphere import ALT_MAX, ALT_MIN, etat_amont
from .paroi import Paroi
from .regimes import regime

ICI = Path(__file__).parent
SEUIL_BIOT = 0.1


def charger_materiaux(chemin=None):
    with open(chemin or ICI / "materiaux.yml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def charger_trajectoire(chemin):
    """CSV avec colonnes t (s), altitude (m), mach."""
    with open(chemin, encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    return tuple(np.array([float(l[c]) for l in lignes]) for c in ("t", "altitude", "mach"))


def charger_corps(chemin):
    with open(chemin, encoding="utf-8") as f:
        return yaml.safe_load(f)


def simuler(trajectoire, corps, dt=0.1, materiaux=None):
    """Simule toutes les zones du corps. Renvoie (resultats, avertissements).

    `trajectoire` : tuple (t, altitude, mach) de tableaux ; `corps` : dict lu depuis le YAML.
    `resultats` : dict de listes (t, altitude, mach, regime, puis T_s/q_conv/q_ray par zone).
    """
    materiaux = materiaux or charger_materiaux()
    t_traj, alt_traj, mach_traj = trajectoire
    options = corps.get("options", {})
    delta_T = options.get("delta_T_atmosphere", 0.0)
    env = options.get("environnement_radiatif", "air_local")

    temps = np.arange(t_traj[0], t_traj[-1] + 0.5 * dt, dt)
    alt0 = np.interp(temps[0], t_traj, alt_traj)
    T_init = options.get("T_initiale") or etat_amont(alt0, 0.0, delta_T).T

    parois = {z["nom"]: Paroi(z["couches"], materiaux, T_init, z.get("mince", False))
              for z in corps["zones"]}
    res = {"t": [], "altitude": [], "mach": [], "regime": []}
    for z in corps["zones"]:
        for grandeur in ("T_s", "q_conv", "q_ray", "h"):
            res[f"{z['nom']}.{grandeur}"] = []
    bilan = {z["nom"]: {"entree": 0.0, "E0": parois[z["nom"]].energie()} for z in corps["zones"]}
    duree_regime, biot_max, hors_atm = Counter(), {}, 0

    # Euler implicite : le pas qui mène de t − dt à t utilise les conditions de vol à t, et le
    # résultat est enregistré à t. Le premier instant enregistre l'état initial (aucun pas).
    for k, t in enumerate(temps):
        alt = float(np.interp(t, t_traj, alt_traj))
        mach = float(np.interp(t, t_traj, mach_traj))
        hors_atm += not (ALT_MIN <= alt <= ALT_MAX)
        amont = etat_amont(alt, mach, delta_T)
        nom_regime, niveau, _ = regime(mach)
        duree_regime[(nom_regime, niveau)] += dt
        T_env = amont.T if env == "air_local" else float(env)

        res["t"].append(t); res["altitude"].append(alt); res["mach"].append(mach)
        res["regime"].append(nom_regime)
        for z in corps["zones"]:
            p = parois[z["nom"]]
            h, T_aw, _ = correlations.coefficient(z, amont, p.T_surface, options)
            if k == 0:
                Ts = p.T_surface
                q_conv = h * (T_aw - Ts)
                q_ray = z["emissivite"] * air.SIGMA * (Ts**4 - T_env**4)
            else:
                q_conv, q_ray = p.pas(dt, h, T_aw, z["emissivite"], T_env)
                bilan[z["nom"]]["entree"] += (q_conv - q_ray) * dt
            if z.get("mince", False):
                biot_max[z["nom"]] = max(biot_max.get(z["nom"], 0.0), p.biot(h))
            for g, v in (("T_s", p.T_surface), ("q_conv", q_conv), ("q_ray", q_ray), ("h", h)):
                res[f"{z['nom']}.{g}"].append(v)

    avertissements = []
    for (nom, niveau), d in sorted(duree_regime.items(), key=lambda x: -x[1]):
        if niveau != "ok":
            avertissements.append(f"Régime {nom} ({niveau}) pendant {d:.1f} s")
    for nom, bi in biot_max.items():
        if bi > SEUIL_BIOT:
            avertissements.append(f"Zone {nom} : Biot max {bi:.2f} > {SEUIL_BIOT} : "
                                  "la paroi mince n'est pas valable, utiliser plusieurs nœuds")
    if hors_atm:
        avertissements.append(f"Altitude hors [{ALT_MIN:.0f}, {ALT_MAX:.0f}] m sur {hors_atm} pas : bornée")
    for nom, b in bilan.items():
        stocke = parois[nom].energie() - b["E0"]
        ecart = abs(stocke - b["entree"]) / max(abs(b["entree"]), abs(stocke), 1e-9)
        if ecart > 0.01:
            avertissements.append(f"Zone {nom} : écart de bilan d'énergie {100 * ecart:.2f} %")
    return res, avertissements, bilan, parois


def ecrire_csv(res, chemin):
    cles = list(res)
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cles)
        for i in range(len(res["t"])):
            w.writerow([res[k][i] if isinstance(res[k][i], str) else f"{res[k][i]:.6g}" for k in cles])
