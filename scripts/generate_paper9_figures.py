#!/usr/bin/env python3
"""Pure-Python PDF 1.4 vector figure generator for Paper IX (Capstone):
Gravitational Decoherence of a Finite-Bandwidth Vacuum.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
PAPER = ROOT / "paper"


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class PDFCanvas:
    def __init__(self, width: float, height: float) -> None:
        self.w = width
        self.h = height
        self.ops: list[str] = []

    def color_stroke(self, r: float, g: float, b: float) -> None:
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} RG")

    def color_fill(self, r: float, g: float, b: float) -> None:
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} rg")

    def linewidth(self, lw: float) -> None:
        self.ops.append(f"{lw:.2f} w")

    def dash(self, pattern: str = "") -> None:
        self.ops.append(f"[{pattern}] 0 d")

    def line(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.ops.append(f"{x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def polyline(self, pts: list[tuple[float, float]]) -> None:
        if len(pts) < 2:
            return
        cmd = [f"{pts[0][0]:.2f} {pts[0][1]:.2f} m"]
        for x, y in pts[1:]:
            cmd.append(f"{x:.2f} {y:.2f} l")
        cmd.append("S")
        self.ops.append(" ".join(cmd))

    def rect(self, x: float, y: float, w: float, h: float, fill: bool = False, stroke: bool = True) -> None:
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self.ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re {op}")

    def circle(self, cx: float, cy: float, r: float, fill: bool = True, stroke: bool = True) -> None:
        k = 0.55228475 * r
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self.ops.append(
            f"{cx + r:.2f} {cy:.2f} m "
            f"{cx + r:.2f} {cy + k:.2f} {cx + k:.2f} {cy + r:.2f} {cx:.2f} {cy + r:.2f} c "
            f"{cx - k:.2f} {cy + r:.2f} {cx - r:.2f} {cy + k:.2f} {cx - r:.2f} {cy:.2f} c "
            f"{cx - r:.2f} {cy - k:.2f} {cx - k:.2f} {cy - r:.2f} {cx:.2f} {cy - r:.2f} c "
            f"{cx + k:.2f} {cy - r:.2f} {cx + r:.2f} {cy - k:.2f} {cx + r:.2f} {cy:.2f} c {op}"
        )

    def text(self, x: float, y: float, s: str, size: float = 8.0, bold: bool = False, align: str = "left", angle_deg: float = 0.0) -> None:
        font = "/F2" if bold else "/F1"
        est_w = len(s) * size * (0.53 if bold else 0.49)
        if align == "center" and angle_deg == 0.0:
            x -= 0.5 * est_w
        elif align == "right" and angle_deg == 0.0:
            x -= est_w
        if angle_deg == 0.0:
            self.ops.append(f"BT {font} {size:.1f} Tf {x:.2f} {y:.2f} Td ({esc(s)}) Tj ET")
        else:
            rad = math.radians(angle_deg)
            c, sn = math.cos(rad), math.sin(rad)
            self.ops.append(f"BT {font} {size:.1f} Tf {c:.4f} {sn:.4f} {-sn:.4f} {c:.4f} {x:.2f} {y:.2f} Tm ({esc(s)}) Tj ET")

    def save(self, path: Path) -> None:
        stream = ("\n".join(self.ops) + "\n").encode("latin1")
        objs: list[bytes] = []
        objs.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
        objs.append(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")
        objs.append(
            f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.w:.2f} {self.h:.2f}] "
            f"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>\nendobj\n".encode("latin1")
        )
        objs.append(b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
        objs.append(b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n")
        objs.append(
            f"6 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin1") + stream + b"endstream\nendobj\n"
        )
        out = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for obj in objs:
            offsets.append(len(out))
            out.extend(obj)
        xref_pos = len(out)
        out.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin1"))
        for off in offsets[1:]:
            out.extend(f"{off:010d} 00000 n \n".encode("latin1"))
        out.extend(
            f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin1")
        )
        path.write_bytes(bytes(out))


def draw_box(c: PDFCanvas, x0: float, y0: float, pw: float, ph: float, title: str, xlabel: str, ylabel: str) -> None:
    c.color_stroke(0.15, 0.15, 0.15)
    c.linewidth(0.8)
    c.dash("")
    c.rect(x0, y0, pw, ph, fill=False, stroke=True)
    c.color_fill(0.08, 0.08, 0.08)
    c.text(x0 + 0.5 * pw, y0 + ph + 7.0, title, size=8.5, bold=True, align="center")
    c.text(x0 + 0.5 * pw, y0 - 24.0, xlabel, size=8.0, align="center")
    c.text(x0 - 30.0, y0 + 0.5 * ph - 24.0, ylabel, size=8.0, angle_deg=90.0)


def make_fig1() -> None:
    """Universal Co-Arising Law across Gravity (Purity f_coh(x)) and Atomic Dirac Padé (Z_0(m))."""
    c = PDFCanvas(540.0, 225.0)
    pw, ph = 205.0, 148.0
    x0, y0 = 48.0, 42.0

    # Panel (a): Gravitational Vacuum Purity f_coh(x) & Decohered Wind Fraction 1 - f_coh(x)
    draw_box(c, x0, y0, pw, ph, "(a) Gravitational Vacuum Purity f_coh(x)", "log10(x = |Phi|/c^2)", "State Fraction")
    xmin, xmax = -7.0, -0.2
    ymin, ymax = -0.05, 1.08
    mx = lambda lx: x0 + pw * (lx - xmin) / (xmax - xmin)
    my = lambda v: y0 + ph * (v - ymin) / (ymax - ymin)

    c.color_stroke(0.82, 0.82, 0.82)
    c.linewidth(0.4)
    c.dash("2 2")
    for lx in (-7, -6, -5, -4, -3, -2, -1):
        px = mx(lx)
        c.line(px, y0, px, y0 + ph)
        c.color_fill(0.1, 0.1, 0.1)
        c.text(px, y0 - 11.0, str(lx), size=7.0, align="center")
    for yv in (0.0, 0.5, 1.0):
        py = my(yv)
        c.line(x0, py, x0 + pw, py)
        c.color_fill(0.1, 0.1, 0.1)
        c.text(x0 - 4.0, py - 2.5, f"{yv:.1f}", size=7.0, align="right")

    x0_val = 5.597e-6
    xs = np.logspace(-7, -0.3, 250)
    f_coh = 1.0 / (1.0 + (xs / x0_val) ** 2)
    f_wind = 1.0 - f_coh

    c.color_stroke(0.11, 0.31, 0.45)
    c.linewidth(1.8)
    c.dash("")
    c.polyline([(mx(math.log10(x)), my(float(f))) for x, f in zip(xs, f_coh)])

    c.color_stroke(0.83, 0.33, 0.00)
    c.linewidth(1.8)
    c.dash("4 2")
    c.polyline([(mx(math.log10(x)), my(float(f))) for x, f in zip(xs, f_wind)])

    # Mark regimes
    for xv, lbl, yo in (
        (6e-7, "SPARC", 0.86),
        (5.6e-6, "Cliff", 0.54),
        (8e-5, "CLASH", 0.14),
        (0.5, "BH", 0.14),
    ):
        px = mx(math.log10(xv))
        fv = 1.0 / (1.0 + (xv / x0_val) ** 2)
        c.color_fill(0.11, 0.31, 0.45)
        c.circle(px, my(fv), 2.5, fill=True, stroke=False)
        c.text(px, my(yo), lbl, size=6.4, bold=True, align="center")

    c.color_fill(0.11, 0.31, 0.45)
    c.text(x0 + 6.0, my(0.98), "Water Purity f_coh", size=6.6, bold=True)
    c.color_fill(0.83, 0.33, 0.00)
    c.text(x0 + 96.0, my(0.98), "Wind Mixed 1-f_coh", size=6.6, bold=True)

    # Panel (b): Atomic Relativistic Dirac Padé [0/2] Hierarchy (m = 1, 2, 3.5)
    x1 = 315.0
    draw_box(c, x1, y0, pw, ph, "(b) Atomic Dirac Pade [0/2] Hierarchy", "Atomic Number Z", "R(Z) / R_0 = [1+(Z/Z_0)^2]^-1")
    zmin, zmax = 0.0, 125.0
    mx2 = lambda z: x1 + pw * (z - zmin) / (zmax - zmin)
    my2 = lambda v: y0 + ph * (v - ymin) / (ymax - ymin)

    c.color_stroke(0.82, 0.82, 0.82)
    c.linewidth(0.4)
    c.dash("2 2")
    for zv in (0, 30, 60, 90, 120):
        px = mx2(zv)
        c.line(px, y0, px, y0 + ph)
        c.color_fill(0.1, 0.1, 0.1)
        c.text(px, y0 - 11.0, str(zv), size=7.0, align="center")
    for yv in (0.0, 0.5, 1.0):
        py = my2(yv)
        c.line(x1, py, x1 + pw, py)
        c.color_fill(0.1, 0.1, 0.1)
        c.text(x1 - 4.0, py - 2.5, f"{yv:.1f}", size=7.0, align="right")

    zs = np.linspace(1.0, 120.0, 200)
    for z0_v, col, dp, lbl, yt in (
        (193.80, (0.11, 0.31, 0.45), "", "m=1 (r_e, 2*eta: Z_0=193.8)", 0.82),
        (137.04, (0.07, 0.48, 0.40), "4 2", "m=2 (I_1: Z_0=137.0)", 0.64),
        (103.59, (0.83, 0.33, 0.00), "2 2", "m=3.5 (SO: Z_0=103.6)", 0.44),
    ):
        rv = 1.0 / (1.0 + (zs / z0_v) ** 2)
        c.color_stroke(*col)
        c.linewidth(1.7)
        c.dash(dp)
        c.polyline([(mx2(float(z)), my2(float(r))) for z, r in zip(zs, rv)])
        c.color_fill(*col)
        c.text(x1 + 8.0, my2(yt - 0.35), lbl, size=6.5, bold=True)

    c.save(PAPER / "fig1_universal_coarising_cross_scale_map.pdf")


def make_fig2() -> None:
    """Exp 86: Pure-State Shock/Interference vs. Decohered Mixed-State Free Transmission."""
    prof = json.loads((RESULTS / "01_collision_profiles.json").read_text())
    c = PDFCanvas(540.0, 225.0)
    pw, ph = 205.0, 148.0
    x0, y0 = 48.0, 42.0

    # Panel (a): Post-collision density profile (Pure vs. Decohered Mixed vs. Free Ballistic)
    draw_box(c, x0, y0, pw, ph, "(a) Post-Collision Density (Pure vs Mixed)", "Position x", "Density rho(x)")
    xs = np.array(prof["x_grid"])
    rp = np.array(prof["rho_pure_final"])
    rm = np.array(prof["rho_mix_final"])
    rf = np.array(prof["rho_free_final"])
    xmin, xmax = -7.5, 7.5
    ymin, ymax = -0.02, 0.58
    mx = lambda x: x0 + pw * (x - xmin) / (xmax - xmin)
    my = lambda v: y0 + ph * (v - ymin) / (ymax - ymin)

    c.color_stroke(0.82, 0.82, 0.82)
    c.linewidth(0.4)
    c.dash("2 2")
    for xv in (-6, -3, 0, 3, 6):
        px = mx(xv)
        c.line(px, y0, px, y0 + ph)
        c.color_fill(0.1, 0.1, 0.1)
        c.text(px, y0 - 11.0, str(xv), size=7.0, align="center")
    for yv in (0.0, 0.25, 0.50):
        py = my(yv)
        c.line(x0, py, x0 + pw, py)
        c.color_fill(0.1, 0.1, 0.1)
        c.text(x0 - 4.0, py - 2.5, f"{yv:.2f}", size=6.8, align="right")

    mask = (xs >= xmin) & (xs <= xmax)
    c.color_stroke(0.55, 0.55, 0.55)
    c.linewidth(1.1)
    c.dash("2 2")
    c.polyline([(mx(float(x)), my(float(v))) for x, v in zip(xs[mask], rf[mask])])

    c.color_stroke(0.75, 0.22, 0.17)
    c.linewidth(1.5)
    c.dash("4 2")
    c.polyline([(mx(float(x)), my(float(v))) for x, v in zip(xs[mask], rp[mask])])

    c.color_stroke(0.07, 0.48, 0.40)
    c.linewidth(1.8)
    c.dash("")
    c.polyline([(mx(float(x)), my(float(v))) for x, v in zip(xs[mask], rm[mask])])

    c.color_fill(0.07, 0.48, 0.40)
    c.text(x0 + 5.0, my(0.53), "Mixed (f_coh=0.02): 0.27% dist.", size=6.5, bold=True)
    c.color_fill(0.75, 0.22, 0.17)
    c.text(x0 + 5.0, my(0.47), "Pure (f_coh=1.00): 26.5% dist.", size=6.5, bold=True)
    c.color_fill(0.40, 0.40, 0.40)
    c.text(x0 + 5.0, my(0.41), "Ballistic free streaming (ref)", size=6.4)

    # Panel (b): Entropy S_2(x) & Coherence Cell Holographic Margin
    x1 = 315.0
    draw_box(c, x1, y0, pw, ph, "(b) Vacuum Renyi-2 Entropy S_2(x)", "log10(x = |Phi|/c^2)", "S_2(x) = ln[1+(x/x_0)^2]")
    lx_min, lx_max = -7.0, 0.0
    s_min, s_max = -0.5, 25.0
    mx2 = lambda lx: x1 + pw * (lx - lx_min) / (lx_max - lx_min)
    my2 = lambda s: y0 + ph * (s - s_min) / (s_max - s_min)

    c.color_stroke(0.82, 0.82, 0.82)
    c.linewidth(0.4)
    c.dash("2 2")
    for lx in (-7, -5, -3, -1, 0):
        px = mx2(lx)
        c.line(px, y0, px, y0 + ph)
        c.color_fill(0.1, 0.1, 0.1)
        c.text(px, y0 - 11.0, str(lx), size=7.0, align="center")
    for sv in (0, 5, 10, 15, 20):
        py = my2(sv)
        c.line(x1, py, x1 + pw, py)
        c.color_fill(0.1, 0.1, 0.1)
        c.text(x1 - 4.0, py - 2.5, str(sv), size=7.0, align="right")

    xs2 = np.logspace(-7, -0.1, 200)
    s2 = np.log(1.0 + (xs2 / 5.597e-6) ** 2)
    c.color_stroke(0.11, 0.31, 0.45)
    c.linewidth(1.9)
    c.dash("")
    c.polyline([(mx2(math.log10(x)), my2(float(s))) for x, s in zip(xs2, s2)])

    c.color_fill(0.11, 0.31, 0.45)
    c.text(x1 + 8.0, my2(21.5), "Pure Water (S_2 ~ 0) ->", size=6.6, bold=True)
    c.text(x1 + 8.0, my2(19.0), "Decohered Wind (S_2 ~ 4-5) ->", size=6.6, bold=True)
    c.text(x1 + 8.0, my2(16.5), "BH Horizon (S_2 = 22.8 nats)", size=6.6, bold=True)
    c.color_fill(0.07, 0.48, 0.40)
    c.text(x1 + 8.0, my2(11.5), "Holographic cell check:", size=6.5, bold=True)
    c.text(x1 + 8.0, my2(9.2), "S_cell / S_BH = 6.2e-12 << 1", size=6.5)

    c.save(PAPER / "fig2_pure_vs_mixed_vacuum_decoherence.pdf")


def make_fig3() -> None:
    """Master 9-Paper Architecture & Experimental Falsification Landscape."""
    c = PDFCanvas(540.0, 215.0)
    c.color_fill(0.08, 0.08, 0.08)
    c.text(270.0, 200.0, "Unified 9-Paper Architecture: From Vacuum Decoherence Postulate to Experimental Falsification", size=9.2, bold=True, align="center")

    # Top Level-C Postulate Box
    c.color_fill(0.92, 0.95, 0.99)
    c.color_stroke(0.11, 0.31, 0.45)
    c.linewidth(1.2)
    c.rect(55.0, 154.0, 430.0, 36.0, fill=True, stroke=True)
    c.color_fill(0.11, 0.31, 0.45)
    c.text(270.0, 177.0, "LEVEL C POSTULATE (Paper IX): Gravitational Decoherence of a Finite-Bandwidth Vacuum", size=8.0, bold=True, align="center")
    c.color_fill(0.12, 0.12, 0.12)
    c.text(270.0, 163.0, "One density matrix rho_vac: Purity f_coh(x) = [1+(x/x_0)^2]^-1 | Energy eps_W = a_0^2/(8piG) | Cell lam_D", size=7.2, align="center")

    # Arrows down to Gravity EFT (left) & Relativistic Matter/QED (right)
    c.color_stroke(0.25, 0.25, 0.25)
    c.linewidth(1.0)
    c.line(170.0, 154.0, 150.0, 134.0)
    c.line(370.0, 154.0, 390.0, 134.0)

    # Left Box: Level-A Gravity & Cosmology EFT (Papers I, IV, VI, VII, VIII)
    c.color_fill(0.92, 0.98, 0.94)
    c.color_stroke(0.07, 0.48, 0.40)
    c.rect(18.0, 68.0, 245.0, 66.0, fill=True, stroke=True)
    c.color_fill(0.07, 0.48, 0.40)
    c.text(140.5, 121.0, "LEVEL A: 4D Relativistic EFT (Papers I, IV, VI, VII, VIII)", size=7.6, bold=True, align="center")
    c.color_fill(0.12, 0.12, 0.12)
    c.text(26.0, 108.0, "- Disformal Helmholtz-AQUAL: c_GW=c, gamma_PPN=1, 0 ghosts", size=6.8)
    c.text(26.0, 97.0, "- SPARC 0.116 dex | Zero-cut CLASH chi2=11.96 | Bullet -0.20 kpc", size=6.8)
    c.text(26.0, 86.0, "- Cassini Q_2 0.89s | 10 kAU WB +0.0007% | 5-10 pc OC 95-99.5%", size=6.8)
    c.text(26.0, 75.0, "- Proca UV: c_max=709 km/s, r_V=0.06-5.6 pc, Lya T^2=1.000, BH OK", size=6.8)

    # Right Box: Level-A Atomic, Chemical & QED Sector (Papers II, III, V)
    c.color_fill(0.99, 0.95, 0.91)
    c.color_stroke(0.83, 0.33, 0.00)
    c.rect(277.0, 68.0, 245.0, 66.0, fill=True, stroke=True)
    c.color_fill(0.83, 0.33, 0.00)
    c.text(399.5, 121.0, "LEVEL A: Relativistic Chemistry & QED (Papers II, III, V)", size=7.6, bold=True, align="center")
    c.color_fill(0.12, 0.12, 0.12)
    c.text(285.0, 108.0, "- Zero-param Dirac Pade [0/2]: Z_0(m) = 193.8 / sqrt(m)", size=6.8)
    c.text(285.0, 97.0, "- Blind superheavy I_1 (3.69% OOS), hardness 2*eta (m=1)", size=6.8)
    c.text(285.0, 86.0, "- Sabatier (CN, h_d) catalysis (dBIC=+14.4) | King-plot Yukawa", size=6.8)
    c.text(285.0, 75.0, "- Supercritical QED diving R_cr(Z) | FAIR E_* reach 100x LHC", size=6.8)

    # Bottom Box: Level-B Pre-Registered Falsification Targets
    c.color_stroke(0.25, 0.25, 0.25)
    c.line(140.5, 68.0, 140.5, 52.0)
    c.line(399.5, 68.0, 399.5, 52.0)
    c.color_fill(0.99, 0.93, 0.93)
    c.color_stroke(0.75, 0.22, 0.17)
    c.rect(18.0, 10.0, 504.0, 42.0, fill=True, stroke=True)
    c.color_fill(0.75, 0.22, 0.17)
    c.text(270.0, 40.0, "LEVEL B: Decisive Near-Term Falsification Targets (Zero Post-Hoc Retuning)", size=7.8, bold=True, align="center")
    c.color_fill(0.12, 0.12, 0.12)
    c.text(270.0, 27.5, "Gravity: Gaia DR4 WB (<+0.1% at 10 kAU) vs. 5-15 pc OC tidal tails (95-99.5% MOND) | Euclid/DESI CLASH outskirts | Virgo VLSB-B sigma_*", size=6.6, align="center")
    c.text(270.0, 16.5, "Matter/QED: FAIR/GSI U+U positron peak (E_* <= 10^4 E_S) | Yb+/Ca+ King-plot bounds | Superheavy Fl->Mc cohesion & E119 I_1", size=6.6, align="center")

    c.save(PAPER / "fig3_experimental_falsification_scorecard.pdf")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    print("Generated all 3 Paper IX capstone vector PDF figures.")
