"""Propriétés de l'air : gaz parfait calorifiquement parfait (valable sous Mach 6 environ)."""
import numpy as np

R = 287.053            # J/(kg·K)
GAMMA = 1.4
CP = GAMMA * R / (GAMMA - 1)   # ≈ 1004.7 J/(kg·K)
PR = 0.71
SIGMA = 5.670374419e-8  # Stefan-Boltzmann, W/(m²·K⁴)


def viscosite(T):
    """Viscosité dynamique de l'air, loi de Sutherland (Pa·s)."""
    T = np.asarray(T, dtype=float)
    return 1.458e-6 * T**1.5 / (T + 110.4)


def conductivite(T):
    """Conductivité thermique déduite du Prandtl constant (W/(m·K))."""
    return viscosite(T) * CP / PR


def masse_volumique(p, T):
    return p / (R * T)


def temperature_totale(T, M):
    return T * (1 + 0.5 * (GAMMA - 1) * M**2)


def pression_totale(p, M):
    return p * (1 + 0.5 * (GAMMA - 1) * M**2) ** (GAMMA / (GAMMA - 1))


def choc_droit(M):
    """Rapports à travers un choc droit (M > 1) : (M2, p2/p1, T2/T1)."""
    g = GAMMA
    m2 = np.sqrt((1 + 0.5 * (g - 1) * M**2) / (g * M**2 - 0.5 * (g - 1)))
    p21 = 1 + 2 * g / (g + 1) * (M**2 - 1)
    t21 = p21 * (2 + (g - 1) * M**2) / ((g + 1) * M**2)
    return m2, p21, t21


def pression_arret_derriere_choc(p, M):
    """Pression d'arrêt mesurée par une sonde (Rayleigh-Pitot si M > 1)."""
    if M <= 1:
        return pression_totale(p, M)
    m2, p21, _ = choc_droit(M)
    return p * p21 * pression_totale(1.0, m2)
