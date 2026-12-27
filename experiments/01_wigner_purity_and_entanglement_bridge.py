"""Exp 86 (Paper IX Capstone): Quantum-Information Vacuum Purity, Holographic
Coherence-Cell Bound, Pure vs. Mixed Collision Transmission, and Cross-Scale
9-Paper Portfolio Synthesis Audit.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import vacuum_decoherence_synthesis as vds  # noqa: E402


def main() -> None:
    x0 = 5.596946e-6  # c_max = 709.2 km/s from Water-Wind phase coexistence

    # 1. Vacuum purity & entropy across cosmic environments
    envs = {
        "Solar_System_1AU_MW": 3.0e-7,
        "SPARC_Spiral_Disk": 6.0e-7,
        "Group_Hysteresis_Cliff": 5.6e-6,
        "REXCESS_Cluster": 3.5e-5,
        "CLASH_Massive_Cluster": 8.0e-5,
        "Neutron_Star_Surface": 0.172,
        "Black_Hole_Horizon": 0.500,
    }
    purity_map = {k: vds.vacuum_purity_and_entropy(v, x0=x0) for k, v in envs.items()}

    # 2. Coherence-cell holographic entropy audit across lambda_D window
    cell_audit = {
        f"lamD_{ld:.2f}pc": vds.coherence_cell_info_capacity(ld)
        for ld in (0.10, 0.45, 1.00)
    }

    # 3. Exact 1D Pure-State vs. Decohered Mixed-State Collision Experiment
    coll = vds.simulate_pure_vs_mixed_collision_1d()
    coll_summary = {k: v for k, v in coll.items() if not isinstance(v, list)}

    # 4. Atomic-to-Gravitational Cross-Scale Padé Pole Ledger
    atomic_poles = {
        "Law1_BondLength_m1": {"m": 1.0, "Z0": vds.atomic_pade_z0(1.0)},
        "Law1b_Hardness_m1": {"m": 1.0, "Z0": vds.atomic_pade_z0(1.0)},
        "Law2_Ionization_m2": {"m": 2.0, "Z0": vds.atomic_pade_z0(2.0)},
        "Law3_SpinOrbit_m3.5": {"m": 3.5, "Z0": vds.atomic_pade_z0(3.5)},
    }

    report = {
        "x0_coexistence": x0,
        "Lambda_W_meV": vds.LAMBDA_W_EV * 1e3,
        "vacuum_purity_across_environments": purity_map,
        "coherence_cell_holographic_audit": cell_audit,
        "pure_vs_mixed_collision_summary": coll_summary,
        "atomic_dirac_pade_poles": atomic_poles,
    }
    print(json.dumps(report, indent=2))
    (ROOT / "results").mkdir(parents=True, exist_ok=True)
    (ROOT / "results" / "01_wigner_purity_and_entanglement_bridge.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    # Save full collision profiles for figure generation
    (ROOT / "results" / "01_collision_profiles.json").write_text(
        json.dumps(coll), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
