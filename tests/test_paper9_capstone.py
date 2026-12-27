"""Automated verification suite for Paper IX (Capstone):
Gravitational Decoherence of a Finite-Bandwidth Vacuum.
"""

from __future__ import annotations

import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import vacuum_decoherence_synthesis as vds  # noqa: E402

RESULTS = ROOT / "results"
PAPER = ROOT / "paper"


class TestPaper9Capstone(unittest.TestCase):
    def test_01_co_arising_law_and_purity_limits(self) -> None:
        self.assertAlmostEqual(vds.co_arising_law(0.0, 5.6e-6, 1.0, -1), 1.0, places=15)
        self.assertAlmostEqual(vds.co_arising_law(5.6e-6, 5.6e-6, 1.0, -1), 0.5, places=15)
        self.assertAlmostEqual(vds.co_arising_law(5.6e-6, 5.6e-6, 1.0, +1), 2.0, places=15)
        with self.assertRaises(ValueError):
            vds.co_arising_law(1.0, 1.0, 1.0, 0)

    def test_02_vacuum_purity_spiral_cliff_cluster_horizon(self) -> None:
        d = json.loads((RESULTS / "01_wigner_purity_and_entanglement_bridge.json").read_text())
        pm = d["vacuum_purity_across_environments"]
        # Spiral is pure Water (> 0.98), cliff is 50/50, CLASH is decohered Wind (< 0.01), BH is classical GR (< 1e-9)
        self.assertGreater(pm["SPARC_Spiral_Disk"]["f_coh_purity"], 0.98)
        self.assertAlmostEqual(pm["Group_Hysteresis_Cliff"]["f_coh_purity"], 0.50, delta=0.01)
        self.assertLess(pm["CLASH_Massive_Cluster"]["f_coh_purity"], 0.01)
        self.assertGreater(pm["CLASH_Massive_Cluster"]["N_eff_streams"], 100.0)
        self.assertLess(pm["Black_Hole_Horizon"]["f_coh_purity"], 1e-9)

    def test_03_coherence_cell_holographic_entropy_bound(self) -> None:
        d = json.loads((RESULTS / "01_wigner_purity_and_entanglement_bridge.json").read_text())
        for cell in d["coherence_cell_holographic_audit"].values():
            self.assertTrue(cell["obeys_bekenstein_holographic_bound"])
            self.assertLess(cell["holographic_ratio_S_over_SBH"], 1e-10)

    def test_04_pure_vs_mixed_collision_decoherence_cure(self) -> None:
        d = json.loads((RESULTS / "01_wigner_purity_and_entanglement_bridge.json").read_text())
        cs = d["pure_vs_mixed_collision_summary"]
        # Pure state shows >20% distortion & >1.4x interference spike; mixed state drops distortion >50x to <1%
        self.assertGreater(cs["overlap_interference_spike_ratio"], 1.4)
        self.assertGreater(cs["ballistic_L1_distortion_pure"], 0.20)
        self.assertLess(cs["ballistic_L1_distortion_mixed"], 0.01)
        self.assertGreater(cs["ballistic_L1_distortion_pure"] / cs["ballistic_L1_distortion_mixed"], 50.0)

    def test_05_atomic_dirac_pade_poles_exact(self) -> None:
        self.assertAlmostEqual(vds.atomic_pade_z0(1.0), 193.80, delta=0.02)
        self.assertAlmostEqual(vds.atomic_pade_z0(2.0), 137.04, delta=0.02)
        self.assertAlmostEqual(vds.atomic_pade_z0(3.5), 103.59, delta=0.02)

    def test_06_manuscript_and_figures_exist(self) -> None:
        for fn in (
            "fig1_universal_coarising_cross_scale_map.pdf",
            "fig2_pure_vs_mixed_vacuum_decoherence.pdf",
            "fig3_experimental_falsification_scorecard.pdf",
            "Paper9_Capstone_Vacuum_Decoherence.pdf",
        ):
            p = PAPER / fn
            self.assertTrue(p.exists() and p.stat().st_size > 1500, f"Missing or empty: {p}")

    def test_07_manuscript_publication_hygiene(self) -> None:
        tex = (PAPER / "main.tex").read_text(encoding="utf-8")
        for forbidden in ("github.com", ".py", ".csv", ".json", ".md", "yungcrypt"):
            self.assertNotIn(forbidden, tex, f"Forbidden token {forbidden!r} in paper/main.tex")

    def test_08_epistemic_level_separation_present(self) -> None:
        tex = (PAPER / "main.tex").read_text(encoding="utf-8")
        for req in ("Level~A", "Level~B", "Level~C", "Jacobson2016", "VasubandhuAbhidharma", "Bogomolny1976", "Berezhiani2015"):
            self.assertIn(req, tex, f"Missing required capstone element {req!r}")

    def test_09_level_c_problem1_renyi2_saddle_and_diamond_helmholtz(self) -> None:
        d = json.loads((RESULTS / "02_level_c_problems_1_and_2_derivation.json").read_text())
        p1 = d["problem_1_entanglement_purity_action"]
        self.assertTrue(p1["strictly_convex_everywhere"])
        self.assertLess(p1["max_saddle_rel_err"], 1e-14)
        self.assertLess(p1["max_kernel_rel_err"], 1e-4)
        # Direct library check
        s = vds.renyi2_free_energy_saddle(3.5e-5)
        self.assertLess(s["rel_err"], 1e-14)
        self.assertGreater(s["d2F_dp2_over_eps"], 1.0)

    def test_10_level_c_problem2a_bps_abelian_higgs_identity(self) -> None:
        d = json.loads((RESULTS / "02_level_c_problems_1_and_2_derivation.json").read_text())
        p2a = d["problem_2a_bps_abelian_higgs_lamD_eq_rV"]
        self.assertAlmostEqual(p2a["exact_ratio_lamD_over_rV"], 1.0, places=12)
        self.assertAlmostEqual(p2a["kappa_GL"], 1.0 / math.sqrt(2.0), places=12)
        self.assertGreater(p2a["ratio_m0_unit_over_Rogers21"], 100.0)
        for real in p2a["realizations"].values():
            self.assertTrue(real["above_Rogers21_2e20eV"])
            self.assertTrue(real["pass_bullet_sigma_lt_1"])
        # Direct library check
        bps = vds.bps_abelian_higgs_scales(0.45)
        self.assertAlmostEqual(bps["exact_ratio_lamD_over_rV"], 1.0, places=12)

    def test_11_level_c_problem2b_p2_three_body_lya_collapse_clash(self) -> None:
        d = json.loads((RESULTS / "02_level_c_problems_1_and_2_derivation.json").read_text())
        p2b = d["problem_2b_p2_three_body_lya_and_collapse"]
        # p = 2 clears Lyman-alpha > 0.999 across k = 1..10 h/Mpc
        self.assertGreater(p2b["lyman_alpha_T2_z4p2"]["p2"]["k_1hMpc"], 0.9999)
        self.assertGreater(p2b["lyman_alpha_T2_z4p2"]["p2"]["k_5hMpc"], 0.9995)
        self.assertGreater(p2b["lyman_alpha_T2_z4p2"]["p2"]["k_10hMpc"], 0.9990)
        # Virialized collapse: 0% spiral core, >90% in both clusters
        col = p2b["virialized_collapse_p2_vs_p3_p6"]
        self.assertLess(col["Spiral_5e11"]["p2_retention_vs_cdm_pct"], 1.0)
        self.assertGreater(col["Cluster_3e14"]["p2_retention_vs_cdm_pct"], 90.0)
        self.assertGreater(col["Cluster_1e15"]["p2_retention_vs_cdm_pct"], 95.0)
        # Zero-cut CLASH at derived c_max = 709.2 km/s beats NFW
        cl = p2b["clash_13bin_zero_cut_at_derived_cmax"]
        self.assertLess(cl["chi2_comp"], 12.5)
        self.assertLess(cl["chi2_comp"], cl["chi2_nfw"])
        # Direct library check
        self.assertGreater(vds.three_body_lya_transfer(5.0, p_exp=2), 0.9995)

    def test_12_strong_curvature_diamond_shrinkage_sgb_and_bbn(self) -> None:
        d = json.loads((RESULTS / "03_nonlinear_strong_curvature_qg_backreaction.json").read_text())
        p1 = d["part1_nonlinear_diamond_and_sgb"]
        self.assertLess(p1["gray_weyl_fixed_volume_coeff_rel_err"], 1e-6)
        # Saturn stays in Cassini window, WB stays at 0.45 pc, BH10 sGB > 2000x below LIGO
        sat = p1["diamond_caustic_and_shrinkage_audit"]["Sun_1Msun_at_Saturn_9p58AU"]
        wb = p1["diamond_caustic_and_shrinkage_audit"]["Sun_1Msun_at_10kAU_WB"]
        self.assertGreater(sat["l_eff_pc"], 0.30)
        self.assertAlmostEqual(wb["l_eff_over_lamD"], 1.0, places=8)
        sgb = p1["sgb_wald_bh_hair_audit_10Msun"]
        self.assertTrue(sgb["spontaneous_decoherence_kills_bh_hair"])
        self.assertGreater(sgb["safety_margin_even_at_macro_scale"], 2000.0)
        # Self-consistent BH/NS WEC/NEC + BBN safety + honest r=0 singularity verdict
        p2 = d["part2_self_consistent_bh_ns_backreaction"]
        for obj in p2["compact_object_backreaction"].values():
            self.assertTrue(obj["satisfies_WEC_and_NEC"])
            self.assertLess(obj["delta_b_shadow_over_b_QI"], 1e-20)
        self.assertFalse(p2["interior_singularity_honest_verdict"]["semiclassical_Renyi2_removes_r0_singularity"])
        p3 = d["part3_strong_curvature_flrw_early_universe"]
        self.assertTrue(p3["bbn_T1MeV"]["passes_BBN_cleanly"])
        self.assertLess(p3["bbn_T1MeV"]["delta_N_eff_upper_bound"], 1e-30)

    def test_13_swampland_wgc_and_exact_seesaw_identity(self) -> None:
        d = json.loads((RESULTS / "03_nonlinear_strong_curvature_qg_backreaction.json").read_text())
        p4 = d["part4_swampland_wgc_audit"]
        self.assertLess(p4["exact_seesaw_identity"]["rel_err"], 1e-14)
        self.assertTrue(p4["electric_wgc"]["passes_electric_WGC"])
        self.assertTrue(p4["magnetic_wgc_swampland_catch"]["fundamental_single_U1_in_swampland"])
        self.assertEqual(p4["magnetic_wgc_swampland_catch"]["clockwork_sites_q3_g0p1_to_rescue"], 82)
        for sp in p4["species_scale_audit"].values():
            self.assertTrue(sp["above_LHC_14TeV"])
        # Direct library check
        wgc = vds.bps_wgc_swampland_audit()
        self.assertLess(wgc["seesaw_rel_err"], 1e-14)
        self.assertTrue(wgc["fundamental_single_U1_in_swampland"])

    def test_14_regular_bh_remnant_and_dynamical_qnm_ringdown(self) -> None:
        d = json.loads((RESULTS / "04_uv_regular_bh_and_dynamical_qnm_ringdown.json").read_text())
        p2a = d["part2a_uv_regular_bh_interior"]
        self.assertTrue(p2a["singularity_removed_with_deSitter_core"])
        self.assertAlmostEqual(p2a["core_Kretschmann_num_at_1e-5"], 24.0, places=4)
        self.assertAlmostEqual(p2a["remnant_mass_over_M_Planck"], 0.8976, delta=0.005)
        self.assertTrue(p2a["inner_horizon_mass_inflation_audit"]["suffers_inner_horizon_mass_inflation_when_nonextremal"])
        p2b = d["part2b_dynamical_bh_qnm_ringdown"]
        self.assertTrue(p2b["gr_benchmark_l2_qnm"]["passes_0p5pct_benchmark"])
        self.assertLess(p2b["gr_benchmark_l2_qnm"]["rel_err_omega_R"], 0.001)
        self.assertLess(p2b["gr_benchmark_l2_qnm"]["rel_err_omega_I"], 0.001)
        self.assertAlmostEqual(p2b["regular_core_qnm_shift_10Msun"]["quadratic_scaling_ratio_expected_4"], 4.0, delta=0.05)
        self.assertTrue(p2b["observational_margins_vs_LIGO_ET_LISA"]["passes_LIGO_ET_LISA_cleanly"])
        self.assertLess(p2b["observational_margins_vs_LIGO_ET_LISA"]["total_predicted_BH10_delta_f_over_f"], 1e-10)
        # Direct library check
        rem = vds.hayward_entanglement_remnant_scales(1.5)
        self.assertAlmostEqual(rem["remnant_mass_over_M_Planck"], 0.8976, delta=0.005)

    def test_15_open_quantum_lindblad_and_keldysh_derivation(self) -> None:
        d = json.loads((RESULTS / "05_open_quantum_lindblad_keldysh_derivation.json").read_text())
        p1 = d["part1_exact_fock_lindblad_derivation"]
        # All 3 initial conditions + full density-matrix superposition converge to f_coh(x_0) = 0.5
        for ic in p1["initial_condition_independence_at_x0"].values():
            self.assertLess(ic["rel_err"], 1e-5)
            self.assertGreater(ic["quantum_entropy_excess_SvN_minus_S2"], 0.25)
        self.assertLess(p1["full_density_matrix_superposition_check"]["rel_err"], 1e-4)
        self.assertLess(p1["max_purity_rel_err"], 1e-4)
        self.assertLess(p1["max_SvN_rel_err"], 1e-4)
        # Keldysh Kramers-Kronig + causal ghost-free poles + Hulse-Taylor PSR B1913+16 safety
        p2 = d["part2_keldysh_retarded_helmholtz"]
        self.assertLess(p2["max_kk_rel_err"], 1e-4)
        for chk in p2["kramers_kronig_helmholtz_checks"]:
            self.assertTrue(chk["causal_and_ghost_free"])
        p3 = d["part3_binary_pulsar_dissipative_lag"]
        self.assertGreater(p3["PSR_B1913p16_Hulse_Taylor"]["passes_Hulse_Taylor_by_factor"], 1e9)
        # Direct library check
        lb = vds.lindblad_thermal_purity_and_entropy(5.596946211704709e-6)
        self.assertAlmostEqual(lb["purity_ss"], 0.5, places=12)
        self.assertGreater(lb["SvN_minus_S2_gap"], 0.26)

    def test_16_exact_paper8_aether_bh_universal_horizon(self) -> None:
        d = json.loads((RESULTS / "06_exact_aether_bh_and_lisa_emri_dichotomy.json").read_text())
        p1 = d["part1_exact_paper8_aether_bh"]
        self.assertAlmostEqual(p1["c_GW_over_c"], 1.0, places=15)
        self.assertAlmostEqual(p1["universal_horizon_rUH_over_RS"], 0.75, delta=1e-4)
        self.assertGreater(p1["spin0_sound_horizon_rs0_over_RS"], 0.75)
        self.assertLess(p1["W_algebraic_factorization_max_err"], 1e-14)
        self.assertLess(p1["T_UH_rel_err"], 1e-9)
        self.assertAlmostEqual(p1["T_UH_over_T_Hawking_GR"], 1.088662, delta=1e-5)
        # Direct library check
        uh = vds.paper8_universal_horizon_scales()
        self.assertAlmostEqual(uh["r_UH_over_RS"], 0.75, places=12)

    def test_17_host_halo_lisa_emri_and_smbh_spike_dichotomy(self) -> None:
        d = json.loads((RESULTS / "06_exact_aether_bh_and_lisa_emri_dichotomy.json").read_text())
        sys_d = d["part2_host_halo_smbh_spike_emri_dichotomy"]["host_halo_emri_spike_dichotomy"]
        # Spiral & dwarf EMRIs: 0 rad in Co-Arising vs > 2000 rad in LCDM!
        for k in ("Dwarf_IMBH_1e4Msun_EMRI", "Spiral_SMBH_1e5Msun_EMRI"):
            self.assertEqual(sys_d[k]["LISA_1yr_dephasing_rad_CoArising"], 0.0)
            self.assertGreater(sys_d[k]["LISA_1yr_dephasing_rad_LCDM"], 2000.0)
        # Sgr A*: 0 M_sun inside 1400 R_S vs > 500 M_sun in LCDM
        self.assertEqual(sys_d["MilkyWay_SgrA_4p3e6Msun"]["M_spike_inside_1400RS_Msun_CoArising"], 0.0)
        self.assertGreater(sys_d["MilkyWay_SgrA_4p3e6Msun"]["M_spike_inside_1400RS_Msun_LCDM"], 500.0)
        # Realistic 10^6 M_sun BH in 10^14 M_sun massive group/cluster (4-yr LISA): > 15 rad vs 0 rad in Pure MOND
        grp = sys_d["GroupCluster_1e6Msun_EMRI_4yr"]
        self.assertGreater(grp["LISA_1yr_dephasing_rad_CoArising"], 15.0)
        self.assertEqual(grp["LISA_1yr_dephasing_rad_PureMOND"], 0.0)
        self.assertLess(grp["wind_barrier_force_over_BH_grav_at_10RS"], 1e-50)
        # M87* in Virgo hosts full condensed Wind spike (1.57e7 M_sun inside 1,400 R_S)
        self.assertGreater(sys_d["Virgo_M87_6p5e9Msun"]["M_spike_inside_1400RS_Msun_CoArising"], 1e7)


if __name__ == "__main__":
    unittest.main()
