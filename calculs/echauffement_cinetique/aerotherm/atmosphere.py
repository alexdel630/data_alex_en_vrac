"""Atmosphère US Standard 1976 via la bibliothèque de référence `ambiance`."""
from dataclasses import dataclass

from ambiance import Atmosphere

ALT_MIN, ALT_MAX = -5_000.0, 81_000.0


@dataclass
class EtatAmont:
    altitude: float   # m
    T: float          # K
    p: float          # Pa
    rho: float        # kg/m³
    a: float          # m/s
    M: float
    V: float          # m/s


def etat_amont(altitude, mach, delta_T=0.0):
    """État de l'écoulement amont. `delta_T` décale la température (jour chaud/froid).

    Hors du domaine d'`ambiance`, l'altitude est bornée ; l'appelant doit le signaler.
    """
    h = min(max(altitude, ALT_MIN), ALT_MAX)
    atm = Atmosphere(h)
    T = float(atm.temperature[0]) + delta_T
    p = float(atm.pressure[0])
    rho = p / (287.053 * T)
    a = (1.4 * 287.053 * T) ** 0.5
    return EtatAmont(altitude, T, p, rho, a, mach, mach * a)
