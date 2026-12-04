"""Tests de vérification (le code résout bien les équations) et de plausibilité.

Lancer depuis calculs/echauffement_cinetique : python -m pytest -q
"""
import numpy as np
import pytest

from aerotherm import air, correlations
from aerotherm.atmosphere import etat_amont
from aerotherm.paroi import Paroi
from aerotherm.regimes import regime
from aerotherm.simulation import charger_materiaux, simuler

MAT = charger_materiaux()


def traj_constante(alt, mach, duree):
    return np.array([0.0, duree]), np.array([alt, alt]), np.array([mach, mach])


def corps_une_zone(zone, **options):
    return {"zones": [{"nom": "z", **zone}], "options": options}


PLAQUE_ALU = {"type": "plaque_plane", "x": 1.0, "emissivite": 0.0, "mince": True,
              "couches": [{"materiau": "aluminium", "epaisseur": 0.002}]}
NEZ_ALU = {"type": "point_arret", "rayon": 0.05, "emissivite": 0.0, "mince": True,
           "couches": [{"materiau": "aluminium", "epaisseur": 0.002}]}


# --- Vérification -----------------------------------------------------------------------------

def test_paroi_adiabatique_tend_vers_temperature_de_recuperation():
    res, *_ = simuler(traj_constante(10_000, 3.0, 3000), corps_une_zone(PLAQUE_ALU), dt=0.5)
    amont = etat_amont(10_000, 3.0)
    T_r = correlations.temperature_recuperation(amont.T, 3.0, turbulent=True)
    assert res["z.T_s"][-1] == pytest.approx(T_r, abs=0.5)


def test_point_arret_adiabatique_tend_vers_temperature_totale():
    res, *_ = simuler(traj_constante(10_000, 2.0, 2000), corps_une_zone(NEZ_ALU), dt=0.5)
    T_0 = air.temperature_totale(etat_amont(10_000, 2.0).T, 2.0)
    assert res["z.T_s"][-1] == pytest.approx(T_0, abs=0.5)


def test_paroi_mince_solution_exacte_a_h_impose():
    """Échelon à h et T_aw imposés : T(t) = T_aw − (T_aw − T0)·exp(−t/τ), τ = ρ·c·e/h."""
    m, e, h, T0, T_aw, dt = MAT["aluminium"], 0.002, 120.0, 250.0, 500.0, 0.05
    p = Paroi([{"materiau": "aluminium", "epaisseur": e}], MAT, T0, mince=True)
    tau = m["rho"] * m["cp"] * e / h
    t, T = 0.0, []
    while t < 3 * tau:
        p.pas(dt, h, T_aw, 0.0, 0.0); t += dt; T.append((t, p.T_surface))
    for t, Ts in T[:: len(T) // 10]:
        assert Ts == pytest.approx(T_aw - (T_aw - T0) * np.exp(-t / tau), abs=0.2)


def test_convergence_d_ordre_un_en_pas_de_temps_et_maillage():
    """L'erreur est divisée par ~2 quand on divise dt et la maille par 2 (Euler implicite)."""
    zone = {"type": "plaque_plane", "x": 1.0, "emissivite": 0.85,
            "couches": [{"materiau": "peinture", "epaisseur": 0.0005, "noeuds": 3},
                        {"materiau": "composite", "epaisseur": 0.008, "noeuds": 10}]}
    traj = (np.array([0, 60, 200]), np.array([5_000, 15_000, 15_000]), np.array([0.8, 3.0, 3.0]))

    def run(f, dt):
        z = {**zone, "couches": [{**c, "noeuds": f * c["noeuds"]} for c in zone["couches"]]}
        r, *_ = simuler(traj, corps_une_zone(z), dt=dt)
        return np.array(r["t"]), np.array(r["z.T_s"])

    ref = run(8, 0.0125)
    erreurs = [np.abs(np.interp(t, *ref) - T).mean() for t, T in (run(1, 0.2), run(2, 0.1))]
    assert erreurs[0] / erreurs[1] > 1.7      # ordre ≈ 1
    assert erreurs[1] < 0.05                  # erreur moyenne négligeable au pas 0,1 s


def test_conservation_de_l_energie():
    zone = {"type": "plaque_plane", "x": 2.0, "emissivite": 0.9,
            "couches": [{"materiau": "titane", "epaisseur": 0.004, "noeuds": 8}]}
    traj = (np.array([0, 100, 300, 500]), np.array([0, 18_000, 18_000, 3_000]), np.array([0.5, 3.5, 3.5, 0.6]))
    _, avert, bilan, parois = simuler(traj, corps_une_zone(zone), dt=0.1)
    b = bilan["z"]
    stocke = parois["z"].energie() - b["E0"]
    assert stocke == pytest.approx(b["entree"], rel=0.01, abs=10)
    assert not any("bilan" in a for a in avert)


def test_descente_en_temperature_apres_deceleration():
    zone = {**PLAQUE_ALU, "emissivite": 0.85}
    traj = (np.array([0, 300, 310, 900]), np.array([15_000] * 4), np.array([3.0, 3.0, 0.5, 0.5]))
    res, *_ = simuler(traj, corps_une_zone(zone), dt=0.1)
    t, Ts = np.array(res["t"]), np.array(res["z.T_s"])
    T_chaud, T_fin = np.interp(305, t, Ts), Ts[-1]
    T_r_lent = correlations.temperature_recuperation(etat_amont(15_000, 0.5).T, 0.5, True)
    assert T_fin < T_chaud - 100                       # la paroi s'est nettement refroidie
    assert T_fin == pytest.approx(T_r_lent, abs=5)     # vers l'équilibre de la phase lente


def test_disjonction_des_regimes():
    assert regime(0.5)[0] == "subsonique"
    assert regime(1.0)[1] == "attention"
    assert regime(3.0) == regime(1.2)[:1] + regime(3.0)[1:] and regime(3.0)[1] == "ok"
    assert regime(5.5)[1] == "attention"
    assert regime(6.5)[1] == "hors validite"


def test_avertissement_hors_validite_au_dela_de_mach_6():
    _, avert, *_ = simuler(traj_constante(30_000, 7.0, 10), corps_une_zone(NEZ_ALU), dt=0.5)
    assert any("hors validite" in a for a in avert)


def test_avertissement_biot_paroi_mince_epaisse():
    zone = {"type": "point_arret", "rayon": 0.02, "emissivite": 0.8, "mince": True,
            "couches": [{"materiau": "composite", "epaisseur": 0.01}]}
    _, avert, *_ = simuler(traj_constante(10_000, 3.0, 10), corps_une_zone(zone), dt=0.5)
    assert any("Biot" in a for a in avert)


# --- Comparaison à la bibliothèque de référence pygasflow ---------------------------------------

pygasflow = pytest.importorskip("pygasflow")


def test_fay_riddell_identique_a_pygasflow():
    from pygasflow.atd.avf.heat_flux_sp import heat_flux_fay_riddell
    amont, R_n, T_p = etat_amont(15_000, 3.0), 0.05, 400.0
    h, T_0, d = correlations.point_arret_fay_riddell(amont, R_n, T_p)
    p_e, T_e, rho_e, _ = correlations.conditions_point_arret(amont)
    q_ref = heat_flux_fay_riddell(d["du_dx"], air.PR, air.masse_volumique(p_e, T_p), air.viscosite(T_p),
                                  rho_e, air.viscosite(T_e), air.CP * T_0, air.CP * T_p)
    assert h * (T_0 - T_p) == pytest.approx(float(q_ref), rel=1e-6)


def test_temperature_de_reference_proche_de_pygasflow():
    from pygasflow.atd import reference_temperature
    amont, T_p = etat_amont(15_000, 3.0), 450.0
    T_r = correlations.temperature_recuperation(amont.T, 3.0, True)
    mien = correlations.temperature_reference_eckert(amont.T, 3.0, T_p)
    ref = float(reference_temperature(amont.T, T_p, Tr=T_r))
    assert mien == pytest.approx(ref, rel=0.03)


def test_recuperation_identique_a_pygasflow():
    from pygasflow.atd import recovery_factor, recovery_temperature
    r = float(recovery_factor(air.PR, laminar=False))
    ref = float(recovery_temperature(216.65, 2.5, r))
    assert correlations.temperature_recuperation(216.65, 2.5, True) == pytest.approx(ref, rel=1e-6)


# --- Plausibilité -------------------------------------------------------------------------------

def test_coherence_fay_riddell_sutton_graves_a_mach_5():
    amont, R_n, T_p = etat_amont(25_000, 5.0), 0.05, 500.0
    h_fr, T0, _ = correlations.point_arret_fay_riddell(amont, R_n, T_p)
    h_sg, _, _ = correlations.point_arret_sutton_graves(amont, R_n, T_p)
    assert 0.67 < h_sg / h_fr < 1.5


def test_plausibilite_nez_concorde():
    """Concorde en croisière (Mach 2,02, ≈ 18 km, atmosphère standard).

    Valeur souvent citée : nez ≈ 127 °C (400 K), sans conditions précises. Le modèle donne
    ≈ 388 K : juste sous T_0 = 393 K à cause du rayonnement (ε = 0,85). L'écart de ≈ 12 K est
    documenté dans le README ; le test vérifie l'ordre de grandeur physique, pas une validation.
    """
    nez = {"type": "point_arret", "rayon": 0.1, "emissivite": 0.85, "mince": True,
           "couches": [{"materiau": "aluminium", "epaisseur": 0.002}]}
    res, *_ = simuler(traj_constante(18_000, 2.02, 3600), corps_une_zone(nez), dt=1.0)
    T_0 = air.temperature_totale(etat_amont(18_000, 2.02).T, 2.02)
    assert T_0 - 15 < res["z.T_s"][-1] < T_0
    assert abs(res["z.T_s"][-1] - 400.0) < 15
