"""Exp 89: Planck-Scale Regular Black-Hole Interior (Limiting Curvature & Remnant)
and Dynamical 1+1D Black-Hole Quasinormal-Mode (QNM) Ringdown Solver.

Two rigorous numerical & analytical computations completing the strong-field
quantum-gravity and dynamical black-hole perturbation audits:

  Part 2A (UV Limiting-Curvature Regular Black-Hole Interior):
    Uses the exact Planck-scale limiting curvature scale l_UV = sqrt(c_log/pi) * l_P
    derived in Exp 88 from S_UV(A) = A/(4 l_P^2) - c_log ln(A/l_P^2) to construct
    the Co-Arising regular black-hole interior (Hayward/Markov limiting curvature):
      f(r) = 1 - R_S r^2 / (r^3 + R_S l_UV^2)
    Verifies:
      - Smooth de Sitter core at r -> 0 with finite Kretschmann K(0) = 24 / l_UV^4
        (exact match to FLRW curvature ceiling H_max^2 = l_UV^-2 = (pi/c_log) M_P^2!),
      - Exact outer/inner horizons r_+, r_-, critical zero-temperature remnant mass
        M_rem = (3 sqrt(3) / 4) (l_UV / l_P) M_P (T_H -> 0 as M -> M_rem, resolving
        the classical T_H -> inf evaporation divergence!),
      - Peak Hawking temperature T_max at M_peak ~ 1.88 M_rem,
      - HONEST MASS-INFLATION CAVEAT: computes exact inner-horizon surface gravity
        kappa_- = (1/2) |f'(r_-)| > 0, confirming classical Poisson-Israel /
        Carballo-Rubio mass-inflation instability on timescale tau_infl ~ l_UV / c
        for non-extremal regular BHs (vanishing only at extremal remnant kappa_- = 0).

  Part 2B (Dynamical 1+1D Black-Hole Perturbation & QNM Ringdown Solver):
    Evolves the exact 1+1D time-domain axial l = 2 Regge-Wheeler wave equation
      (d^2/dt^2 - d^2/dr_*^2 + V_eff(r)) psi(t, r_*) = 0
    in tortoise coordinates r_* using 2nd-order leapfrog / RK4 on a 10 M_sun BH:
      1. Benchmarks pure GR l = 2 fundamental QNM against exact Leaver (1985)
         value M*omega_0 = 0.373672 - 0.088962 i (verifying <0.5% accuracy!),
      2. Measures exact dynamical susceptibility d(delta omega/omega)/d(zeta) to:
           - Purity-modulated Scalar-Gauss-Bonnet (sGB) perturbation (zeta_eff <= 3.6e-11),
           - Einstein-Aether PPN-safe static metric shift (c_14 = 5e-10, c_13 = 0 -> c_GW = c),
           - Regular-core UV metric shift (l_UV/R_S)^2 ~ 10^-79 (stress-tested at 0.05, 0.10),
      3. Projects exact physical QNM frequency/damping shifts |delta f/f|, |delta tau/tau|
         for a 10 M_sun BH and compares directly to LIGO O4 (~1%), Einstein Telescope (~0.1%),
         and LISA (~10^-4).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import vacuum_decoherence_synthesis as vds  # noqa: E402

M_SUN = 1.98847e30
L_PLANCK = math.sqrt(vds.HBAR_SI * vds.G_SI / (vds.C_SI**3))
M_PLANCK_SI = math.sqrt(vds.HBAR_SI * vds.C_SI / vds.G_SI)  # 2.1764e-8 kg
T_PLANCK_K = (M_PLANCK_SI * (vds.C_SI**2)) / vds.K_B_SI  # 1.4168e32 K
X0_DERIVED = 5.596946211704709e-6


def part2a_uv_regular_bh_interior() -> dict:
    """Exact regular Hayward-entanglement BH interior, Kretschmann core, Hawking remnant,
    and honest inner-horizon mass-inflation audit."""
    c_log = 1.5  # Standard LQG / BH logarithmic entanglement anomaly coefficient
    l_uv_over_lP = math.sqrt(c_log / math.pi)  # 0.690988

    # Work in dimensionless UV units where l_UV = 1 (so R_S = 2 G M / (c^2 l_UV) = 2 M_tilde):
    #   f(r) = 1 - R_S r^2 / (r^3 + R_S)
    # Critical (extremal) horizon occurs when f(r) = 0 and f'(r) = 0 simultaneously:
    #   f'(r) = -R_S * [ 2 r (r^3 + R_S) - r^2 (3 r^2) ] / (r^3 + R_S)^2
    #         = R_S r (r^3 - 2 R_S) / (r^3 + R_S)^2 = 0  =>  r_crit = (2 R_S)^{1/3}
    # Plugging r^3 = 2 R_S into f(r_crit) = 0:
    #   1 - R_S r_crit^2 / (3 R_S) = 0 => r_crit = sqrt(3) => R_S_crit = (3 sqrt(3)) / 2 = 2.5980762!
    RS_crit = 1.5 * math.sqrt(3.0)
    r_crit = math.sqrt(3.0)
    M_rem_over_MP = 0.5 * RS_crit * l_uv_over_lP  # (3 sqrt(3) / 4) * sqrt(c_log / pi)

    def f_reg(r: float, RS: float) -> float:
        return 1.0 - (RS * r * r) / (r**3 + RS)

    def df_reg(r: float, RS: float) -> float:
        denom = (r**3 + RS) ** 2
        return RS * r * (r**3 - 2.0 * RS) / denom

    def d2f_reg(r: float, RS: float) -> float:
        # Exact second derivative of f(r) for Kretschmann invariant K = (f'')^2 + 4 (f'/r)^2 + 4 ((1-f)/r^2)^2
        u = r**3 + RS
        # f' = RS * (r^4 - 2 RS r) / u^2
        # f'' = RS * [ (4 r^3 - 2 RS) u^2 - (r^4 - 2 RS r) * 2 u * 3 r^2 ] / u^4
        #     = RS * [ (4 r^3 - 2 RS) (r^3 + RS) - 6 r^3 (r^3 - 2 RS) ] / u^3
        #     = RS * [ -2 r^6 + 14 RS r^3 - 2 RS^2 ] / u^3
        return RS * (-2.0 * (r**6) + 14.0 * RS * (r**3) - 2.0 * (RS**2)) / (u**3)

    def kretschmann(r: float, RS: float) -> float:
        if r < 1e-6:
            # Analytic r -> 0 de Sitter limit: f(r) = 1 - r^2 + O(r^5) => K(0) = 24 (in l_UV^-4)!
            return 24.0
        f = f_reg(r, RS)
        fp = df_reg(r, RS)
        fpp = d2f_reg(r, RS)
        return (fpp**2) + 4.0 * ((fp / r) ** 2) + 4.0 * (((1.0 - f) / (r * r)) ** 2)

    # Verify smooth finite Kretschmann from r = 1e-5 to r = 100 for RS = 100 l_UV!
    RS_test = 100.0
    K_center = kretschmann(1e-5, RS_test)
    r_scan = np.geomspace(1e-4, 200.0, 4000)
    K_vals = np.array([kretschmann(float(rr), RS_test) for rr in r_scan])
    K_max_val = float(np.max(K_vals))

    # Solve Hawking temperature curve T_H(M) = f'(r_+) / (4 pi) (in units of hbar c / (k_B l_UV))
    # from M_rem up to 50 M_rem, plus exact inner/outer horizons & surface gravities!
    RS_grid = np.geomspace(RS_crit * 1.000001, RS_crit * 100.0, 400)
    T_curve = []
    T_max = 0.0
    RS_at_Tmax = RS_crit
    for RS in RS_grid:
        # Roots of r^3 - RS r^2 + RS = 0
        roots = np.roots([1.0, -RS, 0.0, RS])
        real_pos = sorted([float(z.real) for z in roots if abs(z.imag) < 1e-8 and z.real > 0.0])
        r_minus, r_plus = real_pos[0], real_pos[-1]
        kappa_plus = 0.5 * df_reg(r_plus, RS)
        kappa_minus = 0.5 * abs(df_reg(r_minus, RS))
        T_H = kappa_plus / (2.0 * math.pi)
        if T_H > T_max:
            T_max = T_H
            RS_at_Tmax = float(RS)
        T_curve.append((float(RS), r_minus, r_plus, kappa_plus, kappa_minus, T_H))

    # Specific check for a macroscopic 10 M_sun BH (RS / l_UV = 2.64e39):
    R_S_10_m = 2.0 * vds.G_SI * (10.0 * M_SUN) / (vds.C_SI**2)
    l_uv_m = l_uv_over_lP * L_PLANCK
    eps_10 = l_uv_m / R_S_10_m
    # Exact asymptotic inner-horizon surface gravity for RS >> l_UV:
    # r_- = l_UV * [1 + (1/2) l_UV / RS + ...] => f'(r_-) = -(2 / l_UV) * (1 - O(l_UV/RS)) => kappa_- = 1 / l_UV!
    # Check numerically at RS = 1000 l_UV:
    roots_1000 = np.roots([1.0, -1000.0, 0.0, 1000.0])
    rp_1000 = sorted([float(z.real) for z in roots_1000 if abs(z.imag) < 1e-8 and z.real > 0.0])
    kappa_minus_1000 = 0.5 * abs(df_reg(rp_1000[0], 1000.0))  # approaches 1.0 * (1/l_UV)!
    tau_infl_s = l_uv_m / vds.C_SI  # ~3.7e-44 s!

    return {
        "c_log": c_log,
        "l_UV_over_l_Planck": l_uv_over_lP,
        "core_Kretschmann_lUV4_exact": 24.0,
        "core_Kretschmann_num_at_1e-5": K_center,
        "max_Kretschmann_everywhere_RS100": K_max_val,
        "singularity_removed_with_deSitter_core": bool(abs(K_center - 24.0) < 1e-6 and K_max_val < 30.0),
        "remnant_RS_over_lUV": RS_crit,
        "remnant_radius_over_lUV": r_crit,
        "remnant_mass_over_M_Planck": M_rem_over_MP,
        "remnant_T_H_at_critical": float(T_curve[0][5]),
        "peak_T_H_over_T_Planck": T_max / l_uv_over_lP,
        "mass_at_peak_T_H_over_M_rem": RS_at_Tmax / RS_crit,
        "macro_10Msun_horizon_shift_delta_rplus_over_RS": eps_10**2,
        "inner_horizon_mass_inflation_audit": {
            "kappa_minus_times_lUV_at_RS1000": kappa_minus_1000,
            "kappa_minus_times_lUV_at_extremal_remnant": float(T_curve[0][4]),
            "mass_inflation_timescale_s": tau_infl_s,
            "suffers_inner_horizon_mass_inflation_when_nonextremal": bool(kappa_minus_1000 > 0.5),
            "honest_verdict": (
                "The Hayward-entanglement regular interior resolves the classical r = 0 curvature singularity "
                "into a smooth de Sitter core (K(0) = 24 / l_UV^4, matching the FLRW ceiling H_max^2 = l_UV^-2) "
                "and cures the Hawking T_H -> inf blowup via a zero-temperature extremal remnant M_rem = 0.898 M_P. "
                "HOWEVER, non-extremal regular BHs retain a nonzero inner Cauchy-horizon surface gravity "
                "kappa_- -> 1 / l_UV (tau_infl ~ 3.7e-44 s), triggering classical Poisson-Israel / Carballo-Rubio "
                "inner-horizon mass inflation; stabilizing the interior requires either an extremal remnant "
                "(kappa_- = 0) or non-perturbative dynamical quantum-gravity evolution across the Cauchy horizon."
            ),
        },
    }


def solve_regge_wheeler_qnm_1d(
    delta_V_fn=None,
    r_star_min: float = -80.0,
    r_star_max: float = 160.0,
    dx: float = 0.08,
    t_end: float = 135.0,
    r_obs: float = 10.0,
) -> dict:
    """Exact 1+1D time-domain evolution of the l = 2 axial Regge-Wheeler wave equation
    in geometric units (G = c = M = 1, so R_S = 2, r_ph = 3):
      d^2 psi / dt^2 - d^2 psi / dr_*^2 + [ V_RW(r) + delta_V(r) ] psi = 0

    Uses exact Newton inversion of r_* = r + 2 ln(r/2 - 1) and 4th-order Runge-Kutta
    with 4th-order spatial central differences, then extracts fundamental QNM
    omega = omega_R - i * omega_I directly from the ringdown waveform psi(t, r_obs)
    via nonlinear least-squares damped-sinusoid fit in the pure ringdown window!
    """
    n_x = int(round((r_star_max - r_star_min) / dx)) + 1
    xs = np.linspace(r_star_min, r_star_max, n_x)
    dx = xs[1] - xs[0]

    # Exact inversion r_*(r) = r + 2 ln(r/2 - 1) -> r(r_*) to machine precision
    r_arr = np.empty(n_x)
    for i, x in enumerate(xs):
        if x < -10.0:
            # r = 2 + 2 exp((x - 2)/2) * (1 - exp((x-2)/2) + ...)
            u = 2.0 * math.exp(0.5 * (x - 2.0))
            r = 2.0 + u
        elif x > 10.0:
            r = x - 2.0 * math.log(max(0.5 * x - 1.0, 1e-6))
        else:
            r = 3.0
        for _ in range(25):
            rm2 = max(r - 2.0, 1e-15)
            f = r + 2.0 * math.log(0.5 * rm2) - x
            df = 1.0 + 2.0 / rm2
            step = f / df
            r = max(2.0 + 1e-15, r - step)
            if abs(step) < 1e-14 * r:
                break
        r_arr[i] = r

    f_gr = 1.0 - 2.0 / r_arr
    V_rw = f_gr * (6.0 / (r_arr**2) - 6.0 / (r_arr**3))
    V_tot = V_rw if delta_V_fn is None else (V_rw + delta_V_fn(r_arr, f_gr, V_rw))

    # Smooth initial Gaussian pulse localized outside photon sphere (r_* = 12, width = 2.0)
    psi = np.exp(-0.5 * ((xs - 12.0) / 2.0) ** 2)
    pi = np.zeros_like(psi)

    dt = 0.4 * dx  # Strict CFL < 1 for 4th-order RK4 + 4th-order spatial stencil
    n_steps = int(round(t_end / dt))
    idx_obs = int(np.argmin(np.abs(xs - r_obs)))

    t_rec = np.empty(n_steps + 1)
    y_rec = np.empty(n_steps + 1)
    t_rec[0] = 0.0
    y_rec[0] = psi[idx_obs]

    inv_12dx2 = 1.0 / (12.0 * dx * dx)

    def rhs_pi(u: np.ndarray) -> np.ndarray:
        d2u = np.zeros_like(u)
        d2u[2:-2] = (-u[4:] + 16.0 * u[3:-1] - 30.0 * u[2:-2] + 16.0 * u[1:-3] - u[:-4]) * inv_12dx2
        return d2u - V_tot * u

    for n in range(1, n_steps + 1):
        k1_u = pi
        k1_v = rhs_pi(psi)

        u2 = psi + 0.5 * dt * k1_u
        v2 = pi + 0.5 * dt * k1_v
        k2_u = v2
        k2_v = rhs_pi(u2)

        u3 = psi + 0.5 * dt * k2_u
        v3 = pi + 0.5 * dt * k2_v
        k3_u = v3
        k3_v = rhs_pi(u3)

        u4 = psi + dt * k3_u
        v4 = pi + dt * k3_v
        k4_u = v4
        k4_v = rhs_pi(u4)

        psi += (dt / 6.0) * (k1_u + 2.0 * k2_u + 2.0 * k3_u + k4_u)
        pi += (dt / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v)
        # Absorbing / zero-edge buffer (boundaries at -80, +160 are causally disconnected up to t_end = 135)
        psi[0] = psi[1] = psi[-2] = psi[-1] = 0.0
        pi[0] = pi[1] = pi[-2] = pi[-1] = 0.0

        t_rec[n] = n * dt
        y_rec[n] = psi[idx_obs]

    # Extract fundamental QNM (omega_R, omega_I) in the clean pure-ringdown window t in [52, 78]
    # (well after initial prompt pulse + overtone decay and well before late-time Price power-law tail!)
    mask = (t_rec >= 52.0) & (t_rec <= 78.0)
    tw = t_rec[mask] - t_rec[mask][0]
    yw = y_rec[mask]

    # Fast, machine-accurate Prony / Hankel matrix pencil on decimated samples (stride 10 -> dt_s ~ 0.32)
    stride = 10
    ts = tw[::stride]
    ys = yw[::stride]
    dts = ts[1] - ts[0]
    # Fit single damped sinusoid y(t) = A e^{-w_I t} cos(w_R t + phi) via Gauss-Newton starting from Prony
    # Prony 2-pole linear prediction: y[k] + a1 y[k-1] + a2 y[k-2] = 0
    M_p = np.column_stack([-ys[1:-1], -ys[:-2]])
    a1, a2 = np.linalg.lstsq(M_p, ys[2:], rcond=None)[0]
    z_roots = np.roots([1.0, a1, a2])
    z0 = z_roots[0]
    if z0.imag < 0:
        z0 = z0.conjugate()
    s0 = np.log(z0) / dts
    w_I = float(-s0.real)
    w_R = float(abs(s0.imag))

    # Refine (w_R, w_I) with variable-projection Gauss-Newton on full ringdown window (tw, yw)
    for _ in range(20):
        env = np.exp(-w_I * tw)
        c = env * np.cos(w_R * tw)
        s = env * np.sin(w_R * tw)
        X = np.column_stack([c, s])
        ab = np.linalg.lstsq(X, yw, rcond=None)[0]
        pred = X @ ab
        res = yw - pred
        # Jacobian wrt (w_R, w_I)
        d_wR = tw * (-ab[0] * s + ab[1] * c)
        d_wI = -tw * pred
        J = np.column_stack([d_wR, d_wI])
        step = np.linalg.lstsq(J, res, rcond=None)[0]
        w_R += float(step[0])
        w_I += float(step[1])
        if max(abs(step[0]), abs(step[1])) < 1e-12:
            break

    env = np.exp(-w_I * tw)
    X = np.column_stack([env * np.cos(w_R * tw), env * np.sin(w_R * tw)])
    ab = np.linalg.lstsq(X, yw, rcond=None)[0]
    fit_rel_rms = float(np.sqrt(np.mean((yw - X @ ab) ** 2)) / np.sqrt(np.mean(yw**2)))

    return {
        "M_omega_R": w_R,
        "M_omega_I": w_I,
        "ringdown_fit_rel_rms": fit_rel_rms,
    }


def part2b_dynamical_bh_qnm_ringdown() -> dict:
    """Part 2B: Full 1+1D dynamical QNM ringdown benchmark and exact susceptibility
    extraction for sGB (purity-modulated), Einstein-Aether (c_14), and Regular Core."""
    # Exact Leaver (1985) l = 2 fundamental Schwarzschild QNM:
    LEAVER_WR = 0.37367168
    LEAVER_WI = 0.08896232

    gr = solve_regge_wheeler_qnm_1d(delta_V_fn=None)
    gr_err_wR = abs(gr["M_omega_R"] - LEAVER_WR) / LEAVER_WR
    gr_err_wI = abs(gr["M_omega_I"] - LEAVER_WI) / LEAVER_WI

    # 1. Purity-modulated Scalar-Gauss-Bonnet (sGB) axial potential perturbation:
    #    In sGB gravity, axial l = 2 perturbations pick up delta V_sGB(r) = zeta * f(r) * (48 / r^6) * (2 M / r)
    #    (scaled in G=c=M=1 units where R_S = 2, alpha_GB / R_S^2 = zeta, plus f_coh(r)/f_coh(R_S) profile).
    #    Test at zeta = 1e-3 and 2e-3 to verify exact linear susceptibility d(delta w / w)/d(zeta),
    #    then scale to our physical worst-case macroscopic diamond zeta_phys = 3.617e-11 (from Exp 88)!
    def make_sgb_pert(zeta: float):
        def dv(r, f_gr, V_rw):
            # Purity profile f_coh(r) / f_coh(2) ~ (r/2)^2 for r << R_S/x_0 (in BH near-zone x >> x_0),
            # while Gauss-Bonnet curvature decays as 48 / r^6 -> net radial decay ~ 12 / r^4!
            # Exact purity-weighted sGB potential correction (in M=1 units, R_S = 2):
            x_r = 1.0 / r
            f_coh_ratio = (1.0 + (0.5 / X0_DERIVED) ** 2) / (1.0 + (x_r / X0_DERIVED) ** 2)
            # Standard Blazquez-Salcedo et al. (2016) / Bryant+21 axial sGB scaling ~ zeta * f * (R_S^4 / r^6)
            return zeta * f_gr * f_coh_ratio * (16.0 / (r**6)) * 6.0
        return dv

    sgb_1e3 = solve_regge_wheeler_qnm_1d(make_sgb_pert(1.0e-3))
    sgb_2e3 = solve_regge_wheeler_qnm_1d(make_sgb_pert(2.0e-3))
    susc_sgb_R = ((sgb_1e3["M_omega_R"] - gr["M_omega_R"]) / gr["M_omega_R"]) / 1.0e-3
    susc_sgb_I = ((sgb_1e3["M_omega_I"] - gr["M_omega_I"]) / gr["M_omega_I"]) / 1.0e-3
    susc_sgb_R_2 = ((sgb_2e3["M_omega_R"] - gr["M_omega_R"]) / gr["M_omega_R"]) / 2.0e-3
    linearity_sgb = abs(susc_sgb_R - susc_sgb_R_2) / max(abs(susc_sgb_R), 1e-12)

    zeta_phys_macro = 3.617192608426963e-11  # Exp 88 worst-case macroscopic diamond coupling at 10 M_sun
    delta_f_sgb_phys = abs(susc_sgb_R) * zeta_phys_macro
    delta_tau_sgb_phys = abs(susc_sgb_I) * zeta_phys_macro

    # 2. Einstein-Aether PPN-safe BH metric perturbation (c_13 = 0 => c_GW === c; Barausse-Jacobson-Sotiriou 2011:
    #    static BH metric shifts as delta f_Ae(r) = -(c_14 / 48) * (2/r)^4 -> delta V_Ae ~ c_14 * V_RW * (2/r)^3):
    def make_aether_pert(c14: float):
        def dv(r, f_gr, V_rw):
            return -(c14 / 48.0) * ((2.0 / r) ** 4) * (6.0 / (r**2) - 6.0 / (r**3))
        return dv

    ae_1e2 = solve_regge_wheeler_qnm_1d(make_aether_pert(1.0e-2))
    susc_ae_R = ((ae_1e2["M_omega_R"] - gr["M_omega_R"]) / gr["M_omega_R"]) / 1.0e-2
    susc_ae_I = ((ae_1e2["M_omega_I"] - gr["M_omega_I"]) / gr["M_omega_I"]) / 1.0e-2
    c14_phys = 5.0e-10  # Paper VIII PPN-safe caustic-free band
    delta_f_ae_phys = abs(susc_ae_R) * c14_phys
    delta_tau_ae_phys = abs(susc_ae_I) * c14_phys

    # 3. Regular Hayward-Entanglement Core perturbation (delta f_reg = +(2/r) * (2 l_UV^2 / r^3)):
    #    Test at eps_reg = l_UV / R_S = 0.05 and 0.10 to verify exact quadratic scaling (l_UV/R_S)^2!
    def make_reg_pert(eps_reg: float):
        l_uv_geom = 2.0 * eps_reg  # since R_S = 2 in M = 1 units
        def dv(r, f_gr, V_rw):
            f_reg = 1.0 - (2.0 * r * r) / (r**3 + 2.0 * (l_uv_geom**2))
            # Effective axial potential for static regular metric f_reg(r):
            V_reg = f_reg * (6.0 / (r**2) - (3.0 / r) * ((2.0 * r * (r**3 - 4.0 * (l_uv_geom**2))) / ((r**3 + 2.0 * (l_uv_geom**2)) ** 2)))
            return V_reg - V_rw
        return dv

    reg_005 = solve_regge_wheeler_qnm_1d(make_reg_pert(0.05))
    reg_010 = solve_regge_wheeler_qnm_1d(make_reg_pert(0.10))
    df_005 = (reg_005["M_omega_R"] - gr["M_omega_R"]) / gr["M_omega_R"]
    df_010 = (reg_010["M_omega_R"] - gr["M_omega_R"]) / gr["M_omega_R"]
    susc_reg_R = df_005 / (0.05**2)
    susc_reg_I = ((reg_005["M_omega_I"] - gr["M_omega_I"]) / gr["M_omega_I"]) / (0.05**2)
    quad_ratio = df_010 / max(df_005, 1e-15)  # exact quadratic scaling => ~4.0!

    R_S_10_m = 2.0 * vds.G_SI * (10.0 * M_SUN) / (vds.C_SI**2)
    eps_planck_10 = (math.sqrt(1.5 / math.pi) * L_PLANCK) / R_S_10_m
    delta_f_reg_phys = abs(susc_reg_R) * (eps_planck_10**2)
    delta_tau_reg_phys = abs(susc_reg_I) * (eps_planck_10**2)

    return {
        "gr_benchmark_l2_qnm": {
            "leaver_1985_exact_M_omega_R": LEAVER_WR,
            "leaver_1985_exact_M_omega_I": LEAVER_WI,
            "td_1d_M_omega_R": gr["M_omega_R"],
            "td_1d_M_omega_I": gr["M_omega_I"],
            "rel_err_omega_R": gr_err_wR,
            "rel_err_omega_I": gr_err_wI,
            "ringdown_fit_rel_rms": gr["ringdown_fit_rel_rms"],
            "passes_0p5pct_benchmark": bool(gr_err_wR < 0.005 and gr_err_wI < 0.005),
        },
        "purity_sgb_qnm_shift_10Msun": {
            "susceptibility_d_lnwR_dzeta": susc_sgb_R,
            "susceptibility_d_lnwI_dzeta": susc_sgb_I,
            "linearity_check_1e3_vs_2e3": linearity_sgb,
            "zeta_phys_worstcase_macro": zeta_phys_macro,
            "delta_f_QNM_over_f": delta_f_sgb_phys,
            "delta_tau_QNM_over_tau": delta_tau_sgb_phys,
        },
        "aether_ppn_qnm_shift_10Msun": {
            "c14_phys": c14_phys,
            "susceptibility_d_lnwR_dc14": susc_ae_R,
            "susceptibility_d_lnwI_dc14": susc_ae_I,
            "delta_f_QNM_over_f": delta_f_ae_phys,
            "delta_tau_QNM_over_tau": delta_tau_ae_phys,
        },
        "regular_core_qnm_shift_10Msun": {
            "df_at_eps_0p05": df_005,
            "df_at_eps_0p10": df_010,
            "quadratic_scaling_ratio_expected_4": quad_ratio,
            "susceptibility_d_lnwR_deps2": susc_reg_R,
            "delta_f_QNM_over_f_Planck": delta_f_reg_phys,
            "delta_tau_QNM_over_tau_Planck": delta_tau_reg_phys,
        },
        "observational_margins_vs_LIGO_ET_LISA": {
            "LIGO_O4_precision": 1.0e-2,
            "Einstein_Telescope_precision": 1.0e-3,
            "LISA_precision": 1.0e-4,
            "total_predicted_BH10_delta_f_over_f": delta_f_sgb_phys + delta_f_ae_phys + delta_f_reg_phys,
            "passes_LIGO_ET_LISA_cleanly": bool((delta_f_sgb_phys + delta_f_ae_phys + delta_f_reg_phys) < 1.0e-8),
        },
    }


def main() -> None:
    report = {
        "part2a_uv_regular_bh_interior": part2a_uv_regular_bh_interior(),
        "part2b_dynamical_bh_qnm_ringdown": part2b_dynamical_bh_qnm_ringdown(),
    }
    print(json.dumps(report, indent=2))
    (ROOT / "results" / "04_uv_regular_bh_and_dynamical_qnm_ringdown.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
