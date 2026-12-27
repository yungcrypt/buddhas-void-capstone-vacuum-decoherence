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


if __name__ == "__main__":
    unittest.main()
