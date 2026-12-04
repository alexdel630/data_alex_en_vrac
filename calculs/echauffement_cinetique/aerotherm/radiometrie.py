"""Lien vers la radiométrie : luminance propre d'une surface grise dans une bande spectrale."""
import numpy as np

H, C, K = 6.62607015e-34, 2.99792458e8, 1.380649e-23


def planck(lam_um, T):
    """Luminance spectrale du corps noir, W/(m²·sr·µm)."""
    lam = np.asarray(lam_um) * 1e-6
    return 2 * H * C**2 / lam**5 / np.expm1(H * C / (lam * K * T)) * 1e-6


def luminance_bande(T, emissivite, bande_um=(3.7, 4.8), n=400):
    """Luminance émise ε·∫B(λ,T)dλ sur la bande (W/(m²·sr)). Surface grise : ε constant."""
    lam = np.linspace(*bande_um, n)
    integrer = getattr(np, "trapezoid", None) or np.trapz
    return emissivite * float(integrer(planck(lam, T), lam))
