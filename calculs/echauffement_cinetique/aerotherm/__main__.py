"""Ligne de commande : python -m aerotherm trajectoire.csv corps.yml [--dt 0.1] [--sortie dossier]."""
import argparse
from pathlib import Path

import numpy as np

from .radiometrie import luminance_bande
from .simulation import charger_corps, charger_trajectoire, ecrire_csv, simuler


def tracer(res, corps, chemin):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = np.array(res["t"])
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True,
                                   gridspec_kw={"height_ratios": [1, 2]})
    ax1.plot(t, res["mach"], color="black", label="Mach")
    ax1b = ax1.twinx()
    ax1b.plot(t, np.array(res["altitude"]) / 1000, color="gray", ls="--", label="Altitude")
    ax1.set_ylabel("Mach"); ax1b.set_ylabel("Altitude (km)")
    ax1.set_title("Profil de vol et température de surface par zone")
    for z in corps["zones"]:
        ax2.plot(t, np.array(res[f"{z['nom']}.T_s"]) - 273.15, label=z["nom"])
    ax2.set_xlabel("Temps (s)"); ax2.set_ylabel("Température de surface (°C)")
    ax2.grid(alpha=0.3); ax2.legend()
    fig.tight_layout()
    fig.savefig(chemin, dpi=130)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("trajectoire"); p.add_argument("corps")
    p.add_argument("--dt", type=float, default=0.1)
    p.add_argument("--sortie", default="resultats")
    p.add_argument("--bande", type=float, nargs=2, default=(3.7, 4.8), metavar=("LMIN", "LMAX"))
    a = p.parse_args()

    corps = charger_corps(a.corps)
    res, avert, _, _ = simuler(charger_trajectoire(a.trajectoire), corps, a.dt)
    out = Path(a.sortie); out.mkdir(parents=True, exist_ok=True)
    ecrire_csv(res, out / "temperatures.csv")
    tracer(res, corps, out / "temperatures.png")

    lignes = ["| Zone | T_s max (°C) | à t (s) | Luminance max (W/m²/sr) |", "|---|---|---|---|"]
    for z in corps["zones"]:
        Ts = np.array(res[f"{z['nom']}.T_s"]); i = int(Ts.argmax())
        L = luminance_bande(Ts[i], z["emissivite"], tuple(a.bande))
        lignes.append(f"| {z['nom']} | {Ts[i] - 273.15:.1f} | {res['t'][i]:.1f} | {L:.3g} |")
    rapport = "\n".join(lignes) + "\n\n## Avertissements\n" + ("\n".join(f"- {x}" for x in avert) or "- aucun")
    (out / "rapport.md").write_text(rapport + "\n", encoding="utf-8")
    print(rapport)


if __name__ == "__main__":
    main()
