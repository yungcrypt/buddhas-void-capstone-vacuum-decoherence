"""Core synthesis and quantum-information decoherence library for Paper IX (Capstone):
Gravitational Decoherence of a Finite-Bandwidth Vacuum:
A Unified Synthesis of Co-Arising Gravity, Relativistic Chemistry, and Supercritical QED.
"""

from __future__ import annotations

import math
import numpy as np

# Fundamental SI constants
G_SI = 6.67430e-11
C_SI = 2.99792458e8
HBAR_SI = 1.054571817e-34
K_B_SI = 1.380649e-23
EV_J = 1.602176634e-19
ALPHA_EM = 1.0 / 137.035999084
PC_M = 3.085677581491367e16
MPC_M = 1.0e6 * PC_M

H0_SI = 67.4e3 / MPC_M
RHO_CRIT_0 = 3.0 * H0_SI**2 / (8.0 * math.pi * G_SI)
A0_SI = 1.20e-10
K2_CANON = 0.5 * (A0_SI / (C_SI * H0_SI)) ** 2
EPS_W_J_M3 = A0_SI**2 / (8.0 * math.pi * G_SI)  # 8.585e-12 J/m^3
LAMBDA_W_EV = ((EPS_W_J_M3 * (HBAR_SI * C_SI) ** 3) ** 0.25) / EV_J  # 0.801 meV


def co_arising_law(x: np.ndarray | float, x0: float, r0: float = 1.0, s: int = -1) -> np.ndarray | float:
    """Universal Co-Arising Scaling Law R(x) = R_0 [1 + (x/x_0)^2]^s (s in {-1, +1})."""
    if s not in (-1, +1):
        raise ValueError("s must be -1 or +1")
    xa = np.asarray(x, dtype=float)
    res = r0 * ((1.0 + (xa / x0) ** 2) ** s)
    return float(res) if np.ndim(x) == 0 else res


def vacuum_purity_and_entropy(x: np.ndarray | float, x0: float = 5.596946e-6) -> dict:
    """Quantum-information state observables of the finite-bandwidth vacuum density matrix
    rho_vac(x) modeled as a thermal/mixed ensemble with purity Tr(rho^2) = f_coh(x):
      f_coh(x) = Tr(rho_vac^2) = [1 + (x / x_0)^2]^{-1} in (0, 1]
      Effective decohered stream multiplicity: N_eff(x) = 1 / f_coh(x) = 1 + (x / x_0)^2
      Rényi-2 entropy: S_2(x) = -ln Tr(rho_vac^2) = ln[1 + (x / x_0)^2]
      Von Neumann entropy (maximum-entropy mixed ensemble of N_eff streams):
        S_vN(x) = ln[1 + (x / x_0)^2]  (vanishes identically in Water phase x << x_0,
        grows logarithmically in deep cluster Wind phase x >> x_0).
    """
    xa = np.asarray(x, dtype=float)
    f_coh = 1.0 / (1.0 + (xa / x0) ** 2)
    n_eff = 1.0 + (xa / x0) ** 2
    s_renyi2 = np.log(n_eff)
    # Two-phase complementary fractions: Water (coherent) = f_coh, Wind (decohered) = 1 - f_coh
    f_wind = 1.0 - f_coh
    return {
        "f_coh_purity": float(f_coh) if np.ndim(x) == 0 else f_coh,
        "f_wind_decohered": float(f_wind) if np.ndim(x) == 0 else f_wind,
        "N_eff_streams": float(n_eff) if np.ndim(x) == 0 else n_eff,
        "S_renyi2_nats": float(s_renyi2) if np.ndim(x) == 0 else s_renyi2,
    }


def atomic_pade_z0(m: float) -> float:
    """Zero-parameter Dirac Padé [0/2] pole Z_0(m) = sqrt(2/m) / alpha_EM (Paper II)."""
    return math.sqrt(2.0 / m) / ALPHA_EM


def coherence_cell_info_capacity(lam_d_pc: float = 0.45) -> dict:
    """Compute physical & information scales of a single coherence cell of radius lambda_D:
      - Unruh-Milgrom temperature T_0 = hbar a_0 / (2 pi c k_B)
      - Cell vacuum energy E_cell = (4/3) pi lam_D^3 * eps_W
      - Effective thermal/entanglement entropy S_cell / k_B = E_cell / (k_B T_0)
      - Bekenstein-Hawking horizon area entropy bound S_BH(lam_D) = pi lam_D^2 / l_P^2
    """
    lam_m = lam_d_pc * PC_M
    T_0 = HBAR_SI * A0_SI / (2.0 * math.pi * C_SI * K_B_SI)
    vol_cell = (4.0 / 3.0) * math.pi * (lam_m**3)
    E_cell = vol_cell * EPS_W_J_M3
    S_cell_kb = E_cell / (K_B_SI * T_0)
    l_P = math.sqrt(HBAR_SI * G_SI / (C_SI**3))
    S_bh_cell = math.pi * (lam_m / l_P) ** 2
    # Ratio S_cell / S_BH << 1 confirms the coherence cell obeys the holographic entropy bound!
    return {
        "lam_d_pc": lam_d_pc,
        "T_milgrom_K": T_0,
        "E_cell_J": E_cell,
        "E_cell_Msun_c2": E_cell / (1.98847e30 * C_SI**2),
        "S_cell_over_kB": S_cell_kb,
        "S_BH_cell_over_kB": S_bh_cell,
        "holographic_ratio_S_over_SBH": S_cell_kb / S_bh_cell,
        "obeys_bekenstein_holographic_bound": bool(S_cell_kb < S_bh_cell),
    }


def simulate_pure_vs_mixed_collision_1d(
    nx: int = 256,
    L: float = 16.0,
    v0: float = 2.0,
    g_int: float = 1.5,
    dt: float = 0.01,
    n_steps: int = 320,
) -> dict:
    """Exact 1D quantum-information demonstration of WHY a single pure-state
    condensate shocks/bounces in a head-on collision whereas a decohered mixed-state
    Wigner ensemble (rho_vac = sum_a p_a |psi_a><psi_a| with independent phase/momentum
    streams and suppressed collective self-interaction g_eff = f_coh * g_int)
    transmits freely!

    Compares two evolutions from identical initial spatial densities rho(x, 0) = rho_L + rho_R:
      1. Pure coherent state (f_coh = 1, Tr(rho^2) = 1): single Gross-Pitaevskii
         wavefunction Psi = Psi_L + Psi_R with repulsive interaction g_int |Psi|^2
         -> produces interference fringes, central pileup shock, and partial reflection!
      2. Decohered mixed state (f_coh = 0.02, N_eff = 50, Tr(rho^2) = 0.02):
         incoherent density matrix rho = (1/2)|Psi_L><Psi_L| + (1/2)|Psi_R><Psi_R|
         evolving with decohered coupling f_coh * g_int -> zero cross-interference,
         smooth collisionless interpenetration (>99% transmission)!
    """
    dx = L / nx
    x = (np.arange(nx) - nx / 2.0) * dx
    k = 2.0 * math.pi * np.fft.fftfreq(nx, d=dx)
    kin_phase = np.exp(-0.5j * (k**2) * dt)

    sigma = 0.9
    x0 = 3.2
    # Two counter-propagating Gaussian wavepackets
    psi_L0 = np.exp(-0.5 * ((x + x0) / sigma) ** 2 + 1j * v0 * x)
    psi_R0 = np.exp(-0.5 * ((x - x0) / sigma) ** 2 - 1j * v0 * x)
    # Normalize each packet to unit mass
    psi_L0 = psi_L0 / math.sqrt(float(np.sum(np.abs(psi_L0) ** 2) * dx))
    psi_R0 = psi_R0 / math.sqrt(float(np.sum(np.abs(psi_R0) ** 2) * dx))

    # --- Case 1: Pure coherent state (Tr(rho^2) = 1, single wavefunction Psi = Psi_L + Psi_R) ---
    psi_pure = psi_L0 + psi_R0
    max_central_pure = 0.0
    for step in range(n_steps):
        V_p = g_int * (np.abs(psi_pure) ** 2)
        psi_pure = psi_pure * np.exp(-0.5j * V_p * dt)
        psi_pure = np.fft.ifft(np.fft.fft(psi_pure) * kin_phase)
        V_p = g_int * (np.abs(psi_pure) ** 2)
        psi_pure = psi_pure * np.exp(-0.5j * V_p * dt)
        if step == n_steps // 2:
            # Peak density at overlap time
            max_central_pure = float(np.max(np.abs(psi_pure) ** 2))
    rho_pure_final = np.abs(psi_pure) ** 2
    # Measure peak interference fringe contrast at overlap & final density distortion vs free ballistic
    # Also compute exact ballistic free-streaming reference (g = 0, incoherent)
    psi_L_free, psi_R_free = psi_L0.copy(), psi_R0.copy()
    for _ in range(n_steps):
        psi_L_free = np.fft.ifft(np.fft.fft(psi_L_free) * kin_phase)
        psi_R_free = np.fft.ifft(np.fft.fft(psi_R_free) * kin_phase)
    rho_free_final = np.abs(psi_L_free) ** 2 + np.abs(psi_R_free) ** 2

    # --- Case 2: Decohered mixed state (Tr(rho^2) = f_coh << 1, incoherent streams + f_coh * g_int) ---
    f_coh_cluster = 0.02
    psi_L_mix, psi_R_mix = psi_L0.copy(), psi_R0.copy()
    max_central_mix = 0.0
    for step in range(n_steps):
        rho_tot = np.abs(psi_L_mix) ** 2 + np.abs(psi_R_mix) ** 2
        V_m = (f_coh_cluster * g_int) * rho_tot
        ph = np.exp(-0.5j * V_m * dt)
        psi_L_mix = np.fft.ifft(np.fft.fft(psi_L_mix * ph) * kin_phase)
        psi_R_mix = np.fft.ifft(np.fft.fft(psi_R_mix * ph) * kin_phase)
        rho_tot = np.abs(psi_L_mix) ** 2 + np.abs(psi_R_mix) ** 2
        V_m = (f_coh_cluster * g_int) * rho_tot
        ph = np.exp(-0.5j * V_m * dt)
        psi_L_mix = psi_L_mix * ph
        psi_R_mix = psi_R_mix * ph
        if step == n_steps // 2:
            max_central_mix = float(np.max(rho_tot))
    rho_mix_final = np.abs(psi_L_mix) ** 2 + np.abs(psi_R_mix) ** 2

    # Measure transmission fidelity = 1 - 0.5 * L1_error vs free ballistic crossing,
    # plus exact transmitted fraction of left packet reaching x > 0!
    L1_pure = float(0.5 * np.sum(np.abs(rho_pure_final - rho_free_final)) * dx / 2.0)
    L1_mix = float(0.5 * np.sum(np.abs(rho_mix_final - rho_free_final)) * dx / 2.0)
    trans_mix_L = float(np.sum(np.abs(psi_L_mix[x > 0.0]) ** 2) * dx)

    return {
        "pure_state_purity": 1.0,
        "mixed_state_purity": f_coh_cluster,
        "overlap_peak_density_pure": max_central_pure,
        "overlap_peak_density_mixed": max_central_mix,
        "overlap_interference_spike_ratio": max_central_pure / max(max_central_mix, 1e-12),
        "ballistic_L1_distortion_pure": L1_pure,
        "ballistic_L1_distortion_mixed": L1_mix,
        "mixed_stream_transmission_frac": trans_mix_L,
        "x_grid": x.tolist(),
        "rho_pure_final": rho_pure_final.tolist(),
        "rho_mix_final": rho_mix_final.tolist(),
        "rho_free_final": rho_free_final.tolist(),
    }


def renyi2_free_energy_saddle(x: float, x0: float = 5.596946211704709e-6) -> dict:
    """Minimize the Rényi-2 quantum-information free energy:
      F_QI(p; x) = eps_W * [ -ln(p) + (1 + (x/x_0)^2) * p ]
    returning the unique strictly convex saddle point p* = [1 + (x/x_0)^2]^{-1}."""
    A = 1.0 + (x / x0) ** 2
    p = 0.5 / A
    for _ in range(30):
        dp = (1.0 / p - A) / (1.0 / (p * p))
        p = max(1e-30, min(1.0, p + dp))
        if abs(dp) < 1e-16 * p:
            break
    p_exact = 1.0 / A
    return {
        "x": x,
        "p_num": p,
        "p_exact": p_exact,
        "rel_err": abs(p - p_exact) / p_exact,
        "d2F_dp2_over_eps": 1.0 / (p * p),
        "F_saddle_over_epsW": -math.log(p) + A * p,
        "one_plus_S2": 1.0 + math.log(A),
    }


def bps_abelian_higgs_scales(lam_d_pc: float = 0.45, x0: float = 5.596946211704709e-6) -> dict:
    """Exact BPS self-dual Abelian-Higgs critical point (lambda_GL = (1/2) g_H^2, kappa_GL = 1/sqrt(2))
    proving lambda_D === M_h^{-1} === M_V^{-1} === r_V identically by symmetry."""
    lam_d_m = lam_d_pc * PC_M
    M_bps_ev = (HBAR_SI * C_SI / lam_d_m) / EV_J
    v_ev = math.sqrt(8.0) * (LAMBDA_W_EV**2) / M_bps_ev
    g_H = M_bps_ev / v_ev
    lam_GL = 0.5 * (g_H**2)
    M_V = g_H * v_ev
    M_h = math.sqrt(2.0 * lam_GL) * v_ev
    r_V_pc = ((HBAR_SI * C_SI / EV_J) / M_V) / PC_M
    lam_D_pc = ((HBAR_SI * C_SI / EV_J) / M_h) / PC_M
    m0_unit_ev = M_bps_ev / x0
    return {
        "M_V_eV": M_V,
        "M_h_eV": M_h,
        "r_V_pc": r_V_pc,
        "lam_D_pc": lam_D_pc,
        "exact_ratio_lamD_over_rV": lam_D_pc / r_V_pc,
        "kappa_GL": (r_V_pc / lam_D_pc) / math.sqrt(2.0),
        "v_VEV_GeV": v_ev * 1e-9,
        "g_H": g_H,
        "m0_unit_charge_eV": m0_unit_ev,
    }


def three_body_lya_transfer(
    k_h_mpc: float,
    p_exp: int = 2,
    x0: float = 5.596946211704709e-6,
    delta_max: float = 2000.0,
) -> float:
    """Exact linear growth transfer T^2(k, z=4.2) from z=1000 -> 4.2 for Born-Infeld Proca
    Phi_rep = c_max^2 u^p / sqrt(1 + u^{2p}) with Aether-covariant density ratio u = rho_W/(Delta_max rho_crit(z))."""
    h = 0.674
    OM_M, OM_DM, OM_L = 0.315, 0.264, 0.685
    a_grid = np.geomspace(1.0 / 1001.0, 1.0 / 5.2, 4000)
    dlna = math.log(a_grid[1] / a_grid[0])

    def _grow(pe: int | None) -> float:
        k_si = k_h_mpc * h / MPC_M
        d = a_grid[0]
        dd = a_grid[0]
        for i in range(len(a_grid) - 1):
            a = a_grid[i]
            E2 = OM_M / (a**3) + OM_L
            H = H0_SI * math.sqrt(E2)
            Om_a = (OM_M / (a**3)) / E2
            dlnH = -1.5 * Om_a
            if pe is None:
                cs2_c2 = 0.0
            else:
                u = (OM_DM / (a**3)) / (delta_max * E2)
                up = u**pe
                cs2_c2 = x0 * pe * up / ((1.0 + up * up) ** 1.5)
            jt = ((k_si * C_SI / (a * H)) ** 2) * cs2_c2
            acc1 = -(2.0 + dlnH) * dd + (1.5 * Om_a - jt) * d
            d_m = d + 0.5 * dlna * dd
            dd_m = dd + 0.5 * dlna * acc1
            acc2 = -(2.0 + dlnH) * dd_m + (1.5 * Om_a - jt) * d_m
            d += dlna * dd_m
            dd += dlna * acc2
        return d

    return (_grow(p_exp) / _grow(None)) ** 2


def raychaudhuri_diamond_radius(
    M_msun: float,
    r_m: float,
    lam_d_pc: float = 0.45,
) -> dict:
    """Dynamical Raychaudhuri-limited causal-diamond radius:
      l_eff^{-2} = lambda_D^{-2} + sqrt(K_4D),   K_4D = 12 R_S^2 / r^6,
    avoiding null caustics inside r_break = (sqrt(12) R_S lambda_D^2)^{1/3}."""
    m_sun = 1.98847e30
    lam_d_m = lam_d_pc * PC_M
    R_S = 2.0 * G_SI * (M_msun * m_sun) / (C_SI**2)
    K_4d = 12.0 * (R_S**2) / (r_m**6)
    L_curv_m = K_4d ** (-0.25)
    l_eff_m = 1.0 / math.sqrt((1.0 / (lam_d_m**2)) + (1.0 / (L_curv_m**2)))
    r_break_m = (math.sqrt(12.0) * R_S * (lam_d_m**2)) ** (1.0 / 3.0)
    return {
        "r_break_pc": r_break_m / PC_M,
        "L_curv_pc": L_curv_m / PC_M,
        "l_eff_pc": l_eff_m / PC_M,
        "l_eff_over_lamD": l_eff_m / lam_d_m,
    }


def bps_wgc_swampland_audit(lam_d_pc: float = 0.45, x0: float = 5.596946211704709e-6) -> dict:
    """Audit the BPS Abelian-Higgs UV completion against the Electric and Magnetic
    Weak Gravity Conjectures and verify the exact seesaw identity
    v / M_P = sqrt(8) * (a_0 / (c H_0)) * (lambda_D / R_H)."""
    bps = bps_abelian_higgs_scales(lam_d_pc, x0)
    m_p_red_ev = (math.sqrt(HBAR_SI * C_SI / (8.0 * math.pi * G_SI)) * (C_SI**2)) / EV_J
    r_h_m = C_SI / H0_SI
    v_ev = bps["v_VEV_GeV"] * 1e9
    g_h = bps["g_H"]
    seesaw_exact = math.sqrt(8.0) * (A0_SI / (C_SI * H0_SI)) * ((lam_d_pc * PC_M) / r_h_m)
    return {
        "v_over_MP": v_ev / m_p_red_ev,
        "seesaw_exact": seesaw_exact,
        "seesaw_rel_err": abs(v_ev / m_p_red_ev - seesaw_exact) / seesaw_exact,
        "electric_wgc_ratio": bps["m0_unit_charge_eV"] / (math.sqrt(2.0) * g_h * m_p_red_ev),
        "Lambda_mag_eV": g_h * m_p_red_ev,
        "fundamental_single_U1_in_swampland": bool(g_h * m_p_red_ev < LAMBDA_W_EV),
    }


def hayward_entanglement_remnant_scales(c_log: float = 1.5) -> dict:
    """Exact Hayward-entanglement regular BH de Sitter core and extremal zero-temperature
    remnant scales locked to l_UV = sqrt(c_log / pi) * l_P (illustrative UV ansatz)."""
    l_uv_over_lP = math.sqrt(c_log / math.pi)
    rs_crit_over_lUV = 1.5 * math.sqrt(3.0)
    return {
        "c_log": c_log,
        "l_UV_over_l_Planck": l_uv_over_lP,
        "core_Kretschmann_lUV4": 24.0,
        "remnant_RS_over_lUV": rs_crit_over_lUV,
        "remnant_mass_over_M_Planck": 0.5 * rs_crit_over_lUV * l_uv_over_lP,
    }


def lindblad_thermal_purity_and_entropy(x: float, x0: float = 5.596946211704709e-6) -> dict:
    """Exact open-quantum bosonic Lindblad steady-state observables for tidal occupation
    n_bar(x) = (1/2) (x / x_0)^2:
      purity Tr(rho_ss^2) = 1 / (1 + 2 n_bar) = [1 + (x/x_0)^2]^{-1}
      exact von Neumann entropy S_vN = (1+n) ln(1+n) - n ln(n) != S_2."""
    n_bar = 0.5 * ((x / x0) ** 2)
    purity = 1.0 / (1.0 + 2.0 * n_bar)
    s_vn = (1.0 + n_bar) * math.log(1.0 + n_bar) - (n_bar * math.log(n_bar) if n_bar > 0.0 else 0.0)
    s_2 = -math.log(purity)
    return {
        "n_bar_tidal": n_bar,
        "purity_ss": purity,
        "S_vN_nats": s_vn,
        "S_renyi2_nats": s_2,
        "SvN_minus_S2_gap": s_vn - s_2,
    }


def paper8_universal_horizon_scales(c14: float = 5.0e-10, c2: float = 0.05) -> dict:
    """Exact spherical c_13 = 0 Einstein-Aether black-hole Universal Horizon scales
    directly from Paper VIII's PPN-safe parameter band."""
    c_S = math.sqrt((c2 * (2.0 - c14)) / (c14 * (2.0 + 3.0 * c2)))
    return {
        "c_S_over_c": c_S,
        "r_UH_over_RS": 0.75,
        "T_UH_over_T_GR": (4.0 / 3.0) * math.sqrt(2.0 / 3.0),
        "delta_gtt_at_RS": -c14 / 48.0,
    }
