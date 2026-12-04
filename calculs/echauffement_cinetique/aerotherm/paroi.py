"""Conduction 1D transitoire dans une paroi multicouche (volumes finis, Euler implicite).

Nœud 0 = surface extérieure (température vue par la radiométrie). Face intérieure adiabatique.
Le cas « paroi mince » est une paroi à un seul nœud (température uniforme).
"""
import numpy as np
from scipy.linalg import solve_banded

from .air import SIGMA


class Paroi:
    def __init__(self, couches, materiaux, T_initiale, mince=False):
        """`couches` : liste de dicts {materiau, epaisseur (m), noeuds (≥ 2)}, de l'extérieur vers l'intérieur."""
        self.epaisseur = sum(c["epaisseur"] for c in couches)
        self.r_thermique = sum(c["epaisseur"] / materiaux[c["materiau"]]["k"] for c in couches)
        if mince:
            capa = sum(materiaux[c["materiau"]]["rho"] * materiaux[c["materiau"]]["cp"] * c["epaisseur"]
                       for c in couches)
            self.C = np.array([capa])
            self.G = np.array([])
        else:
            C, G = [0.0], []
            for c in couches:
                m = materiaux[c["materiau"]]
                n = max(int(c.get("noeuds", 5)), 2)
                dx = c["epaisseur"] / (n - 1)
                for _ in range(n - 1):        # n−1 segments : demi-capacités aux deux extrémités
                    C[-1] += 0.5 * m["rho"] * m["cp"] * dx
                    C.append(0.5 * m["rho"] * m["cp"] * dx)
                    G.append(m["k"] / dx)
            self.C, self.G = np.array(C), np.array(G)
        self.T = np.full(len(self.C), float(T_initiale))

    @property
    def T_surface(self):
        return self.T[0]

    def energie(self):
        """Énergie stockée par unité de surface (J/m²), à une constante près."""
        return float(np.sum(self.C * self.T))

    def pas(self, dt, h, T_aw, emissivite, T_env):
        """Avance d'un pas. Renvoie (q_conv, q_ray) en W/m² évalués à la nouvelle température."""
        n = len(self.C)
        Tn = self.T
        # Rayonnement linéarisé autour de T^n : εσ(T⁴) ≈ εσ(Tn⁴ + 4Tn³(T − Tn))
        a_ray = 4 * emissivite * SIGMA * Tn[0] ** 3
        b_ray = emissivite * SIGMA * (3 * Tn[0] ** 4 + T_env**4)

        diag = self.C / dt
        sup = np.zeros(n)        # coefficient de T[i+1] dans la ligne i
        inf = np.zeros(n)        # coefficient de T[i-1] dans la ligne i
        rhs = self.C / dt * Tn
        for i, g in enumerate(self.G):
            diag[i] += g
            diag[i + 1] += g
            sup[i] = -g
            inf[i + 1] = -g
        diag[0] += h + a_ray
        rhs[0] += h * T_aw + b_ray

        ab = np.zeros((3, n))
        ab[0, 1:] = sup[:-1]
        ab[1] = diag
        ab[2, :-1] = inf[1:]
        self.T = solve_banded((1, 1), ab, rhs)

        Ts = self.T[0]
        q_conv = h * (T_aw - Ts)
        # Forme linéarisée cohérente avec le système résolu : bilan d'énergie exact à chaque pas
        q_ray = emissivite * SIGMA * (Tn[0] ** 4 + 4 * Tn[0] ** 3 * (Ts - Tn[0]) - T_env**4)
        return q_conv, q_ray

    def biot(self, h):
        """Nombre de Biot de la paroi entière : h·R_thermique (R = Σ e_i/k_i)."""
        return h * self.r_thermique
