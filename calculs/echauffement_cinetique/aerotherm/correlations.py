"""Corrélations de flux convectif par type de zone.

Chaque fonction renvoie (h, T_aw, details) : coefficient d'échange h (W/m²/K) et température de
paroi adiabatique T_aw (K), tels que le flux convectif entrant vaut q = h·(T_aw − T_paroi).
Un flux négatif (air plus froid que la paroi) refroidit la paroi : c'est la phase de descente.

Références :
- Eckert, E. R. G. (1955). Engineering relations for friction and heat transfer to surfaces
  in high velocity flow. J. Aeronautical Sciences 22(8).
- Fay, J. A., Riddell, F. R. (1958). Theory of stagnation point heat transfer in dissociated
  air. J. Aeronautical Sciences 25(2).
- Sutton, K., Graves, R. A. (1971). A general stagnation-point convective-heating equation
  for arbitrary gas mixtures. NASA TR R-376.
- Anderson, J. D. Hypersonic and High-Temperature Gas Dynamics, AIAA (chap. 6).
"""
import numpy as np

from . import air

H_MIN = 5.0             # W/m²/K : convection naturelle résiduelle (engin quasi immobile)
K_SUTTON_GRAVES = 1.7415e-4   # kg^0.5/m, air terrestre, unités SI


def facteur_recuperation(turbulent):
    return air.PR ** (1 / 3) if turbulent else air.PR ** 0.5


def temperature_recuperation(T, M, turbulent):
    r = facteur_recuperation(turbulent)
    return T * (1 + r * 0.5 * (air.GAMMA - 1) * M**2)


def temperature_reference_eckert(T_e, M_e, T_p):
    """T*/T_e = 1 + 0.032·M_e² + 0.58·(T_p/T_e − 1)."""
    return T_e * (1 + 0.032 * M_e**2 + 0.58 * (T_p / T_e - 1))


def plaque_plane(amont, x, T_p, re_transition=5e5, tout_turbulent=False):
    """Plaque plane à incidence nulle, conditions amont, méthode de la température de référence."""
    re_x = amont.rho * amont.V * x / air.viscosite(amont.T)
    turbulent = tout_turbulent or re_x > re_transition
    T_aw = temperature_recuperation(amont.T, amont.M, turbulent)
    if amont.V < 1.0:
        return H_MIN, amont.T, {"Re_x": re_x, "turbulent": turbulent}
    T_ref = temperature_reference_eckert(amont.T, amont.M, T_p)
    rho_ref = air.masse_volumique(amont.p, T_ref)
    re_ref = rho_ref * amont.V * x / air.viscosite(T_ref)
    if turbulent:
        st = 0.0296 * re_ref**-0.2 * air.PR ** (-2 / 3)
    else:
        st = 0.332 * re_ref**-0.5 * air.PR ** (-2 / 3)
    h = max(st * rho_ref * air.CP * amont.V, H_MIN)
    return h, T_aw, {"Re_x": re_x, "turbulent": turbulent, "T_ref": T_ref}


def conditions_point_arret(amont):
    """Conditions au bord de la couche limite au point d'arrêt : (p_e, T_e, rho_e, du/dx·R_n)."""
    T_e = air.temperature_totale(amont.T, amont.M)
    p_e = air.pression_arret_derriere_choc(amont.p, amont.M)
    rho_e = air.masse_volumique(p_e, T_e)
    # Gradient de vitesse newtonien : du_e/dx = (1/R_n)·sqrt(2·(p_e − p_inf)/rho_e)
    gradient_fois_rayon = np.sqrt(max(2 * (p_e - amont.p) / rho_e, 0.0))
    return p_e, T_e, rho_e, gradient_fois_rayon


def point_arret_fay_riddell(amont, rayon, T_p):
    """Point d'arrêt sphérique, Fay-Riddell en gaz parfait (Le = 1, sans dissociation).

    q = 0.763·Pr^-0.6·(ρ_w·μ_w)^0.1·(ρ_e·μ_e)^0.4·sqrt(du_e/dx)·(h_0 − h_w)
    """
    p_e, T_e, rho_e, grad_r = conditions_point_arret(amont)
    if amont.V < 1.0:
        return H_MIN, amont.T, {"methode": "convection naturelle"}
    du_dx = grad_r / rayon
    rho_w = air.masse_volumique(p_e, T_p)
    coef = (0.763 * air.PR**-0.6 * (rho_w * air.viscosite(T_p)) ** 0.1
            * (rho_e * air.viscosite(T_e)) ** 0.4 * np.sqrt(du_dx))
    h = max(coef * air.CP, H_MIN)            # q = coef·cp·(T_0 − T_p)
    return h, T_e, {"methode": "Fay-Riddell", "du_dx": du_dx}


def point_arret_sutton_graves(amont, rayon, T_p):
    """Point d'arrêt, Sutton-Graves : q_paroi_froide = k·sqrt(ρ/R_n)·V³, corrigé paroi chaude."""
    T_0 = air.temperature_totale(amont.T, amont.M)
    q_froid = K_SUTTON_GRAVES * np.sqrt(amont.rho / rayon) * amont.V**3
    # q = q_froid·(1 − h_w/h_0) = q_froid·(T_0 − T_p)/T_0  ->  h = q_froid / T_0
    h = max(q_froid / T_0, H_MIN)
    return h, T_0, {"methode": "Sutton-Graves"}


def point_arret(amont, rayon, T_p, methode="auto"):
    """Choix de la corrélation : Fay-Riddell sous Mach 5, Sutton-Graves au-delà (mode auto)."""
    if methode == "sutton_graves" or (methode == "auto" and amont.M >= 5.0):
        return point_arret_sutton_graves(amont, rayon, T_p)
    return point_arret_fay_riddell(amont, rayon, T_p)


def coefficient(zone, amont, T_p, options):
    """Aiguillage selon le type de zone déclaré dans le fichier du corps."""
    t = zone["type"]
    if t == "point_arret":
        return point_arret(amont, zone["rayon"], T_p, options.get("methode_point_arret", "auto"))
    if t == "plaque_plane":
        return plaque_plane(amont, zone["x"], T_p, options.get("re_transition", 5e5),
                            options.get("tout_turbulent", False))
    raise NotImplementedError(f"type de zone « {t} » prévu en phase 2 (bord d'attaque, cône)")
