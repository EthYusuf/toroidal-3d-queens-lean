#!/usr/bin/env python3
"""
generate_papers.py
Generates 6 publication-grade 300-DPI figures (TR & EN), Computer Modern display
equations, and two journal-quality PDF manuscripts:
  - paper/Toroidal_3D_Queens_TR.pdf
  - paper/Toroidal_3D_Queens_EN.pdf
"""

import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
PAPER_DIR = ROOT / "paper"
FIG_TR = PAPER_DIR / "figures_tr"
FIG_EN = PAPER_DIR / "figures_en"
EQ_DIR = PAPER_DIR / "equations"

for d in (PAPER_DIR, FIG_TR, FIG_EN, EQ_DIR):
    d.mkdir(parents=True, exist_ok=True)

# Matplotlib global styling for crisp academic publication graphics
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "mathtext.fontset": "cm",
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

# Color palette (academic navy / teal / crimson / slate)
NAVY = "#1B365D"
TEAL = "#0D7377"
CRIMSON = "#B91C1C"
AMBER = "#B45309"
SLATE = "#334155"
LIGHT_BG = "#F1F5F9"
CALLOUT_BG = "#EFF6FF"
THEOREM_BG = "#F8FAFC"


def load_coords(n: int, k: int) -> List[Tuple[int, int, int]]:
    p = RESULTS_DIR / f"record_N{n}_k{k}.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    return [tuple(c) for c in data["coords"]]


# =============================================================================
# EQUATION RENDERER (Computer Modern 350 DPI PNG)
# =============================================================================
def render_equation(name: str, latex: str, fontsize: int = 14) -> Path:
    out = EQ_DIR / f"{name}.png"
    fig = plt.figure(figsize=(8.0, 0.9), dpi=350)
    fig.patch.set_facecolor("white")
    fig.text(0.5, 0.5, f"${latex}$", ha="center", va="center", fontsize=fontsize, color="#0F172A")
    fig.savefig(out, dpi=350, bbox_inches="tight", pad_inches=0.06, facecolor="white")
    plt.close(fig)
    return out


# =============================================================================
# FIGURE 1: 2D TORUS WRAP-AROUND + 3D 13 QUEEN DIRECTIONS
# =============================================================================
def make_fig1(lang: str, out_dir: Path) -> Path:
    is_tr = (lang == "tr")
    fig = plt.figure(figsize=(10.5, 4.6), dpi=300)

    # Panel A: 2D Torus wrap-around (N=5)
    ax1 = fig.add_subplot(1, 2, 1)
    n = 5
    for x in range(n):
        for y in range(n):
            fc = "#F8FAFC" if (x + y) % 2 == 0 else "#E2E8F0"
            ax1.add_patch(Rectangle((x, y), 1, 1, facecolor=fc, edgecolor="#94A3B8", lw=0.7))

    # Highlight diagonal through (1, 1) wrapping mod 5: (1,1),(2,2),(3,3),(4,4),(0,0)
    diag = [(1, 1), (2, 2), (3, 3), (4, 4), (0, 0)]
    for (x, y) in diag:
        ax1.add_patch(Rectangle((x, y), 1, 1, facecolor="#DBEAFE", edgecolor="#2563EB", lw=1.2, alpha=0.85))
    # Anti-diagonal through (1,1): (1,1),(2,0),(3,4),(4,3),(0,2)
    anti = [(2, 0), (3, 4), (4, 3), (0, 2)]
    for (x, y) in anti:
        ax1.add_patch(Rectangle((x, y), 1, 1, facecolor="#FEE2E2", edgecolor="#DC2626", lw=1.2, alpha=0.85))

    # Queen at (1, 1)
    ax1.scatter([1.5], [1.5], s=260, c=NAVY, zorder=5, edgecolors="white", linewidths=1.5)
    ax1.text(1.5, 1.5, "Q", color="white", ha="center", va="center", fontsize=11, fontweight="bold", zorder=6)

    # Wrap-around arrows
    ax1.annotate("", xy=(5.15, 4.95), xytext=(4.55, 4.55),
                 arrowprops=dict(arrowstyle="->", color="#2563EB", lw=2.0))
    ax1.annotate("", xy=(0.45, 0.45), xytext=(-0.15, -0.05),
                 arrowprops=dict(arrowstyle="->", color="#2563EB", lw=2.0))
    ax1.annotate("", xy=(2.5, -0.2), xytext=(2.5, 0.35),
                 arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.8, ls="--"))
    ax1.annotate("", xy=(3.5, 4.65), xytext=(3.5, 5.2),
                 arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.8, ls="--"))

    ax1.set_xlim(-0.35, 5.35)
    ax1.set_ylim(-0.35, 5.35)
    ax1.set_xticks([i + 0.5 for i in range(n)])
    ax1.set_xticklabels([str(i) for i in range(n)], fontsize=9)
    ax1.set_yticks([i + 0.5 for i in range(n)])
    ax1.set_yticklabels([str(i) for i in range(n)], fontsize=9)
    ax1.set_aspect("equal")
    ax1.set_xlabel("x (mod 5)", fontsize=9.5, color=SLATE)
    ax1.set_ylabel("y (mod 5)", fontsize=9.5, color=SLATE)
    ax1.set_title(
        "(a) Torus Sarmalama Mantığı (N = 5)" if is_tr else "(a) Toroidal Wrap-Around Intuition (N = 5)",
        fontsize=10.5, fontweight="bold", color=NAVY, pad=10
    )

    # Panel B: 3D 13 Queen Attack Lines
    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    axes_dirs = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    face_dirs = [(1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1)]
    space_dirs = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]

    for i, (dx, dy, dz) in enumerate(axes_dirs):
        lbl = ("3 Eksen (Kale)" if is_tr else "3 Axis lines (Rook)") if i == 0 else None
        ax2.plot([-dx, dx], [-dy, dy], [-dz, dz], color="#2563EB", lw=2.6, label=lbl)
    for i, (dx, dy, dz) in enumerate(face_dirs):
        lbl = ("6 Yüzey Köşegeni (Fil)" if is_tr else "6 Face diagonals (Bishop)") if i == 0 else None
        ax2.plot([-dx, dx], [-dy, dy], [-dz, dz], color=TEAL, lw=1.7, ls="--", alpha=0.85, label=lbl)
    for i, (dx, dy, dz) in enumerate(space_dirs):
        lbl = ("4 Uzay Köşegeni" if is_tr else "4 Space diagonals") if i == 0 else None
        ax2.plot([-dx, dx], [-dy, dy], [-dz, dz], color=CRIMSON, lw=1.8, ls="-.", alpha=0.9, label=lbl)

    ax2.scatter([0], [0], [0], s=140, c=NAVY, edgecolors="white", linewidths=1.2, zorder=10)
    ax2.set_xlim(-1.1, 1.1)
    ax2.set_ylim(-1.1, 1.1)
    ax2.set_zlim(-1.1, 1.1)
    ax2.set_xticks([-1, 0, 1])
    ax2.set_yticks([-1, 0, 1])
    ax2.set_zticks([-1, 0, 1])
    ax2.set_xlabel("dx", fontsize=8.5, labelpad=2)
    ax2.set_ylabel("dy", fontsize=8.5, labelpad=2)
    ax2.set_zlabel("dz", fontsize=8.5, labelpad=2)
    ax2.view_init(elev=22, azim=35)
    ax2.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor="white", framealpha=0.92)
    ax2.set_title(
        "(b) 3B Vezirin 13 Tehdit Doğrultusu" if is_tr else "(b) 13 Queen Attack Lines in 3D",
        fontsize=10.5, fontweight="bold", color=NAVY, pad=10
    )

    plt.tight_layout(pad=1.6)
    out = out_dir / "fig1_torus_and_13_directions.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


# =============================================================================
# FIGURE 2: SYMMETRY BREAKING (ORIGIN SHADOW + B_3 CANONICAL CONE FOR N=7)
# =============================================================================
def attacks_torus(n: int, a: Tuple[int, int, int], b: Tuple[int, int, int]) -> bool:
    if a == b:
        return True
    dx = (b[0] - a[0]) % n
    dy = (b[1] - a[1]) % n
    dz = (b[2] - a[2]) % n
    if (dy == 0 and dz == 0) or (dx == 0 and dz == 0) or (dx == 0 and dy == 0):
        return True
    if dz == 0 and (dx == dy or (dx + dy) % n == 0):
        return True
    if dy == 0 and (dx == dz or (dx + dz) % n == 0):
        return True
    if dx == 0 and (dy == dz or (dy + dz) % n == 0):
        return True
    if dx == dy and dy == dz:
        return True
    if dx == dy and (dx + dz) % n == 0:
        return True
    if dx == dz and (dx + dy) % n == 0:
        return True
    if dy == dz and (dx + dy) % n == 0:
        return True
    return False


def make_fig2(lang: str, out_dir: Path) -> Path:
    is_tr = (lang == "tr")
    fig = plt.figure(figsize=(10.5, 4.5), dpi=300)
    n = 7

    # Panel A: Threat shadow vs safe cells on Q_7^3
    ax1 = fig.add_subplot(1, 2, 1)
    labels = [
        "Elenen Hücreler\n(Orijin Tehdidi)" if is_tr else "Eliminated Cells\n(Origin Attack Shadow)",
        "Kalan Aday\nHücreler" if is_tr else "Remaining Candidate\nCells",
        "Kanonik B3 Konisi\n(2. Vezir Adayları)" if is_tr else "Canonical B3 Cone\n(2nd Queen Orbits)",
    ]
    blocked = sum(1 for x in range(n) for y in range(n) for z in range(n) if attacks_torus(n, (0, 0, 0), (x, y, z)))
    remaining = n**3 - blocked
    cone = [
        (x, y, z)
        for x in range(n // 2 + 1)
        for y in range(x, n // 2 + 1)
        for z in range(y, n // 2 + 1)
        if not attacks_torus(n, (0, 0, 0), (x, y, z))
    ]
    vals = [blocked, remaining, len(cone)]
    bar_colors = [CRIMSON, TEAL, NAVY]
    bars = ax1.bar(labels, vals, color=bar_colors, width=0.55, edgecolor="#1E293B", lw=0.8)
    for bar, v in zip(bars, vals):
        pct = 100.0 * v / (n**3)
        ax1.text(bar.get_x() + bar.get_width() / 2.0, v + 6, f"{v}\n({pct:.1f}%)",
                 ha="center", va="bottom", fontsize=9, fontweight="bold", color="#0F172A")
    ax1.set_ylim(0, 320)
    ax1.set_ylabel("Hücre Sayısı (Toplam N³ = 343)" if is_tr else "Number of Cells (Total N³ = 343)", fontsize=9.2, color=SLATE)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.set_title(
        "(a) N = 7 İçin Simetri Kırma İndirgemesi (16.464×)" if is_tr else "(a) Symmetry Reduction on N = 7 (16,464× Factor)",
        fontsize=10.2, fontweight="bold", color=NAVY, pad=10
    )
    ax1.tick_params(axis="x", labelsize=8.5)

    # Panel B: 3D Canonical Cone C_7 (10 exact points)
    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    xs = [p[0] for p in cone]
    ys = [p[1] for p in cone]
    zs = [p[2] for p in cone]
    ax2.scatter([0], [0], [0], s=180, c=CRIMSON, marker="*", label="(0,0,0) Sabit 1. Vezir" if is_tr else "(0,0,0) Fixed 1st Queen", zorder=10)
    ax2.scatter(xs, ys, zs, s=95, c=NAVY, edgecolors="white", linewidths=1.0,
                label=f"Kanonik Koni C_7 ({len(cone)} yörünge)" if is_tr else f"Canonical Cone C_7 ({len(cone)} orbits)", zorder=8)
    for (x, y, z) in cone:
        ax2.text(x + 0.08, y + 0.08, z + 0.08, f"({x},{y},{z})", fontsize=7.0, color="#1E293B")

    # Draw simplex boundary 0 <= x <= y <= z <= 3
    verts = [(0, 0, 0), (0, 0, 3), (0, 3, 3), (3, 3, 3)]
    edges = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    for i, j in edges:
        p1, p2 = verts[i], verts[j]
        ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], color="#94A3B8", ls="--", lw=1.0)

    ax2.set_xlim(-0.2, 3.4)
    ax2.set_ylim(-0.2, 3.4)
    ax2.set_zlim(-0.2, 3.4)
    ax2.set_xticks([0, 1, 2, 3])
    ax2.set_yticks([0, 1, 2, 3])
    ax2.set_zticks([0, 1, 2, 3])
    ax2.set_xlabel("x₂", fontsize=9)
    ax2.set_ylabel("y₂", fontsize=9)
    ax2.set_zlabel("z₂", fontsize=9)
    ax2.view_init(elev=20, azim=-48)
    ax2.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor="white")
    ax2.set_title(
        "(b) Oktahedral B₃ Kanonik Konisi (0 ≤ x₂ ≤ y₂ ≤ z₂ ≤ 3)" if is_tr else "(b) Octahedral B₃ Canonical Cone (0 ≤ x₂ ≤ y₂ ≤ z₂ ≤ 3)",
        fontsize=10.0, fontweight="bold", color=NAVY, pad=10
    )

    plt.tight_layout(pad=1.5)
    out = out_dir / "fig2_symmetry_breaking.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


# =============================================================================
# FIGURE 3: 3D SCATTER VISUALIZATION OF VERIFIED RECORD WITNESSES (N=5, 7, 8)
# =============================================================================
def make_fig3(lang: str, out_dir: Path) -> Path:
    is_tr = (lang == "tr")
    fig = plt.figure(figsize=(11.5, 4.1), dpi=300)
    cases = [
        (5, 7, "N = 5, k = 7 (Kesin)" if is_tr else "N = 5, k = 7 (Exact)"),
        (7, 19, "N = 7, k = 19 (Paralel Z3)" if is_tr else "N = 7, k = 19 (Parallel Z3)"),
        (8, 26, "N = 8, k = 26 (Modüler + ILS)" if is_tr else "N = 8, k = 26 (Modular + ILS)"),
    ]
    cmap = plt.cm.viridis

    for idx, (n, k, title) in enumerate(cases, 1):
        coords = load_coords(n, k)
        ax = fig.add_subplot(1, 3, idx, projection="3d")
        xs = [c[0] for c in coords]
        ys = [c[1] for c in coords]
        zs = [c[2] for c in coords]
        cols = [cmap(z / max(1, n - 1)) for z in zs]

        # Drop lines to z=0 plane for depth readability
        for x, y, z in coords:
            ax.plot([x, x], [y, y], [0, z], color="#CBD5E1", lw=0.8, ls=":", zorder=1)
        ax.scatter(xs, ys, zs, s=62 if n <= 5 else 46, c=cols, edgecolors="#0F172A", linewidths=0.7, depthshade=False, zorder=5)

        ax.set_xlim(-0.4, n - 0.6)
        ax.set_ylim(-0.4, n - 0.6)
        ax.set_zlim(-0.4, n - 0.6)
        ax.set_xticks(range(n))
        ax.set_yticks(range(n))
        ax.set_zticks(range(n))
        ax.tick_params(labelsize=7.5)
        ax.set_xlabel("x", fontsize=8.5, labelpad=1)
        ax.set_ylabel("y", fontsize=8.5, labelpad=1)
        ax.set_zlabel("z", fontsize=8.5, labelpad=1)
        ax.view_init(elev=22, azim=38)
        ax.set_title(title, fontsize=9.8, fontweight="bold", color=NAVY, pad=6)

    plt.tight_layout(pad=1.2)
    out = out_dir / "fig3_3d_witnesses.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


# =============================================================================
# FIGURE 4: LAYER-BY-LAYER Z-SLICE MAPS FOR N=7 (k=19) AND N=8 (k=26)
# =============================================================================
def make_fig4(lang: str, out_dir: Path) -> Path:
    is_tr = (lang == "tr")
    fig, axes = plt.subplots(2, 8, figsize=(11.8, 3.6), dpi=300)

    # Row 0: N=7, k=19 (7 slices, 8th cell hidden)
    coords7 = load_coords(7, 19)
    for z in range(8):
        ax = axes[0, z]
        if z >= 7:
            ax.axis("off")
            continue
        n = 7
        for x in range(n):
            for y in range(n):
                fc = "#F8FAFC" if (x + y) % 2 == 0 else "#E2E8F0"
                ax.add_patch(Rectangle((x, y), 1, 1, facecolor=fc, edgecolor="#CBD5E1", lw=0.4))
        slice_q = [(x, y) for (x, y, zz) in coords7 if zz == z]
        for (x, y) in slice_q:
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=TEAL, edgecolor=NAVY, lw=0.8))
            ax.text(x + 0.5, y + 0.5, "Q", color="white", ha="center", va="center", fontsize=6.5, fontweight="bold")
        ax.set_xlim(0, n)
        ax.set_ylim(0, n)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect("equal")
        ax.set_title(f"N=7, z={z} ({len(slice_q)})", fontsize=7.5, fontweight="bold", color=NAVY, pad=3)

    # Row 1: N=8, k=26 (8 slices)
    coords8 = load_coords(8, 26)
    for z in range(8):
        ax = axes[1, z]
        n = 8
        for x in range(n):
            for y in range(n):
                fc = "#F8FAFC" if (x + y) % 2 == 0 else "#E2E8F0"
                ax.add_patch(Rectangle((x, y), 1, 1, facecolor=fc, edgecolor="#CBD5E1", lw=0.4))
        slice_q = [(x, y) for (x, y, zz) in coords8 if zz == z]
        for (x, y) in slice_q:
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=CRIMSON, edgecolor="#7F1D1D", lw=0.8))
            ax.text(x + 0.5, y + 0.5, "Q", color="white", ha="center", va="center", fontsize=6.0, fontweight="bold")
        ax.set_xlim(0, n)
        ax.set_ylim(0, n)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect("equal")
        ax.set_title(f"N=8, z={z} ({len(slice_q)})", fontsize=7.5, fontweight="bold", color=CRIMSON, pad=3)

    fig.suptitle(
        "Katman Bazlı (z-Kesiti) Vezir Yerleşimleri: Üst Sıra N = 7 (k = 19), Alt Sıra N = 8 (k = 26)"
        if is_tr else
        "Layer-by-Layer (z-Slice) Verified Placements: Top Row N = 7 (k = 19), Bottom Row N = 8 (k = 26)",
        fontsize=10.2, fontweight="bold", color=NAVY, y=0.99
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94], pad=0.6)
    out = out_dir / "fig4_layer_slices_N7_N8.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


# =============================================================================
# FIGURE 5: GROWTH SCALING, UPPER BOUND N^2, PACKING DENSITY & LEAN 4 TIMES
# =============================================================================
def make_fig5(lang: str, out_dir: Path) -> Path:
    is_tr = (lang == "tr")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.3), dpi=300)

    ns = np.array([3, 4, 5, 6, 7, 8, 9])
    ks = np.array([1, 4, 7, 8, 19, 26, 27])
    exact_mask = np.array([True, True, True, False, False, False, False])
    ns_ext = np.array([3, 4, 5, 6, 7, 8, 9, 10, 11])

    # Panel A: Discovered alpha(Q_N^3) vs N^2 upper bound & N=11 exact point
    ax1.plot(ns_ext, ns_ext**2, "--", color="#64748B", lw=1.6, label="Üst Sınır N² (Güvercin Yuvası)" if is_tr else "Upper Bound N² (Pigeonhole)")
    ax1.plot(ns, ks, "-", color=NAVY, lw=2.0, alpha=0.8)
    ax1.scatter(ns[exact_mask], ks[exact_mask], s=85, c=TEAL, edgecolors="white", lw=1.2, zorder=6,
                label="Kesin Değer (Z3 UNSAT + Lean 4)" if is_tr else "Exact Value (Z3 UNSAT + Lean 4)")
    ax1.scatter(ns[~exact_mask], ks[~exact_mask], s=85, c=CRIMSON, marker="D", edgecolors="white", lw=1.2, zorder=6,
                label="Doğrulanmış Alt Sınır (Lean 4)" if is_tr else "Verified Lower Bound (Lean 4)")
    ax1.scatter([11], [121], s=110, c=AMBER, marker="*", edgecolors="#0F172A", lw=0.8, zorder=7,
                label="Teorem 1: N = 11 ⇒ α = 121 (N²)" if is_tr else "Theorem 1: N = 11 ⇒ α = 121 (N²)")

    for n_val, k_val, ex in zip(ns, ks, exact_mask):
        lbl = f"{k_val}" if ex else f"{k_val}+"
        ax1.annotate(lbl, (n_val, k_val), textcoords="offset points", xytext=(0, 8),
                     ha="center", fontsize=8.5, fontweight="bold", color="#0F172A")

    ax1.set_xlabel("Torus Boyutu N" if is_tr else "Torus Dimension N", fontsize=9.5, color=SLATE)
    ax1.set_ylabel("Bağımsız Vezir Sayısı α(Q_N³)" if is_tr else "Independent Queens α(Q_N³)", fontsize=9.5, color=SLATE)
    ax1.set_xticks(ns_ext)
    ax1.set_ylim(0, 135)
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="upper left", fontsize=7.6, frameon=True, facecolor="white")
    ax1.set_title(
        "(a) Keşfedilen Sınırlar ve Kuadratik Üst Sınır (N²)" if is_tr else "(a) Discovered Bounds vs. Quadratic Upper Bound (N²)",
        fontsize=10.0, fontweight="bold", color=NAVY, pad=8
    )

    # Panel B: Packing density rho(N) = k / N^2 + Lean 4 verification time (warm)
    density = 100.0 * ks / (ns**2)
    lean_times = np.array([1.50, 1.56, 1.58, 1.49, 1.64, 1.68, 1.90])  # warm Lean 4 kernel times

    color_bar = "#1D4ED8"
    bars = ax2.bar(ns - 0.18, density, width=0.36, color=color_bar, alpha=0.85,
                   label="Doluluk Oranı k / N² (%)" if is_tr else "Packing Density k / N² (%)")
    for b, d_val in zip(bars, density):
        ax2.text(b.get_x() + b.get_width() / 2.0, d_val + 1.2, f"{d_val:.1f}%",
                 ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=color_bar)

    ax2.set_xlabel("Torus Boyutu N" if is_tr else "Torus Dimension N", fontsize=9.5, color=SLATE)
    ax2.set_ylabel("Katman Başına Doluluk k / N² (%)" if is_tr else "Density Ratio k / N² (%)", fontsize=9.2, color=color_bar)
    ax2.set_xticks(ns)
    ax2.set_ylim(0, 60)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    ax2b = ax2.twinx()
    ax2b.plot(ns + 0.18, lean_times, "o-", color=TEAL, lw=2.0, markersize=6,
              label="Lean 4 Çekirdek Doğrulama Süresi (sn)" if is_tr else "Lean 4 Kernel Proof Time (s)")
    ax2b.set_ylabel("Lean 4 Doğrulama Süresi (sn)" if is_tr else "Lean 4 Verification Time (s)", fontsize=9.2, color=TEAL)
    ax2b.set_ylim(0.0, 2.45)

    # Combined legend
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.6, frameon=True, facecolor="white")
    ax2.set_title(
        "(b) Paketleme Yoğunluğu ve Lean 4 Doğrulama Hızı" if is_tr else "(b) Packing Density & Lean 4 Verification Speed",
        fontsize=10.0, fontweight="bold", color=NAVY, pad=8
    )

    plt.tight_layout(pad=1.5)
    out = out_dir / "fig5_scaling_and_bounds.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


# =============================================================================
# FIGURE 6: HYBRID DISCOVERY & FORMAL VERIFICATION PIPELINE ARCHITECTURE
# =============================================================================
def make_fig6(lang: str, out_dir: Path) -> Path:
    is_tr = (lang == "tr")
    fig, ax = plt.subplots(figsize=(11.2, 2.7), dpi=300)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 2.8)
    ax.axis("off")

    boxes_tr = [
        ("1. Çizge Modeli", "Q_N³ = (Z/NZ)³\n13 Vezir Doğrultusu\nBitmask Temsili", "#EFF6FF", NAVY),
        ("2. Hibrit Ön-Arama", "1B/2B Modüler Şablon\n(N-1→N) Aktarım\n1-2 Takaslı ILS", "#F0FDFA", TEAL),
        ("3. Paralel Z3", "8 Çekirdek CDCL/PB\nOrijin + B₃ Konisi\nArtırmalı k+1 Arama", "#FEF2F2", CRIMSON),
        ("4. Bağımsız Kontrol", "Saf Python Doğrulayıcı\nAtomik JSON Kaydı\nÇakışma = 0 Şartı", "#FFFBEB", AMBER),
        ("5. Lean 4 & Zenodo", "Otomatik .lean Üretimi\nby decide (exit=0)\nDOI: 25243998", "#ECFDF5", "#047857"),
    ]
    boxes_en = [
        ("1. Graph Model", "Q_N³ = (Z/NZ)³\n13 Queen Directions\nBitmask Adjacency", "#EFF6FF", NAVY),
        ("2. Hybrid Warm-Start", "1D/2D Modular Grids\n(N-1→N) Lifting\n1-to-2 Swap ILS", "#F0FDFA", TEAL),
        ("3. Parallel Z3", "8-Core CDCL/PB\nOrigin + B₃ Cone\nIncremental k+1", "#FEF2F2", CRIMSON),
        ("4. Independent Check", "Zero-Dep Python\nAtomic JSON Write\n0-Conflict Gate", "#FFFBEB", AMBER),
        ("5. Lean 4 & Zenodo", "Auto .lean Emission\nby decide (exit=0)\nDOI: 25243998", "#ECFDF5", "#047857"),
    ]
    boxes = boxes_tr if is_tr else boxes_en

    x_positions = [0.2, 2.6, 5.0, 7.4, 9.8]
    w, h = 2.15, 1.85
    y0 = 0.45

    for i, ((title, body, bg, border), x0) in enumerate(zip(boxes, x_positions)):
        rect = FancyBboxPatch(
            (x0, y0), w, h,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            facecolor=bg, edgecolor=border, linewidth=1.6
        )
        ax.add_patch(rect)
        ax.text(x0 + w / 2, y0 + h - 0.34, title, ha="center", va="center",
                fontsize=8.6, fontweight="bold", color=border)
        ax.plot([x0 + 0.15, x0 + w - 0.15], [y0 + h - 0.58, y0 + h - 0.58], color=border, lw=0.8, alpha=0.5)
        ax.text(x0 + w / 2, y0 + 0.62, body, ha="center", va="center",
                fontsize=7.6, color="#1E293B", linespacing=1.45)

        if i < len(boxes) - 1:
            arrow = FancyArrowPatch(
                (x0 + w + 0.08, y0 + h / 2),
                (x_positions[i + 1] - 0.08, y0 + h / 2),
                arrowstyle="-|>,head_length=6,head_width=3.5",
                color="#475569", lw=1.6
            )
            ax.add_patch(arrow)

    ax.text(
        6.1, 2.55,
        "Uçtan Uca Otomatik Keşif, Bağımsız Doğrulama ve Biçimsel İspat Mimarisi (discovery_56h.py)"
        if is_tr else
        "End-to-End Automated Discovery, Independent Verification & Formal Certification Pipeline (discovery_56h.py)",
        ha="center", va="center", fontsize=9.8, fontweight="bold", color=NAVY
    )

    out = out_dir / "fig6_pipeline_architecture.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


# =============================================================================
# REPORTLAB FONT & STYLE SETUP
# =============================================================================
def register_fonts() -> None:
    fonts_dir = Path(r"C:\Windows\Fonts")
    pdfmetrics.registerFont(TTFont("TimesR", str(fonts_dir / "times.ttf")))
    pdfmetrics.registerFont(TTFont("TimesB", str(fonts_dir / "timesbd.ttf")))
    pdfmetrics.registerFont(TTFont("TimesI", str(fonts_dir / "timesi.ttf")))
    pdfmetrics.registerFont(TTFont("TimesBI", str(fonts_dir / "timesbi.ttf")))
    pdfmetrics.registerFontFamily(
        "TimesR", normal="TimesR", bold="TimesB", italic="TimesI", boldItalic="TimesBI"
    )
    pdfmetrics.registerFont(TTFont("SansR", str(fonts_dir / "segoeui.ttf")))
    pdfmetrics.registerFont(TTFont("SansB", str(fonts_dir / "segoeuib.ttf")))
    pdfmetrics.registerFont(TTFont("MonoR", str(fonts_dir / "consola.ttf")))
    pdfmetrics.registerFont(TTFont("MathSym", str(fonts_dir / "seguisym.ttf")))


_SYM_CHARS = ("∈", "∧", "∨", "⇒", "→", "□", "⊆", "∉")


def fix_syms(text: str) -> str:
    for ch in _SYM_CHARS:
        if ch in text:
            text = text.replace(ch, f"<font name='MathSym'>{ch}</font>")
    return text


_OrigParagraph = Paragraph


def Paragraph(text: str, style: ParagraphStyle, *args, **kwargs):  # type: ignore[override]
    return _OrigParagraph(fix_syms(text), style, *args, **kwargs)


def build_styles() -> Dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "journal_kicker": ParagraphStyle(
            "journal_kicker", parent=base["Normal"], fontName="SansB", fontSize=8.5,
            textColor=colors.HexColor(TEAL), alignment=TA_LEFT, spaceAfter=4,
        ),
        "title": ParagraphStyle(
            "title", parent=base["Title"], fontName="TimesB", fontSize=17.5, leading=22,
            textColor=colors.HexColor(NAVY), alignment=TA_LEFT, spaceAfter=8,
        ),
        "author": ParagraphStyle(
            "author", parent=base["Normal"], fontName="SansB", fontSize=10.5, leading=14,
            textColor=colors.HexColor("#0F172A"), spaceAfter=2,
        ),
        "affil": ParagraphStyle(
            "affil", parent=base["Normal"], fontName="TimesI", fontSize=9.2, leading=12.5,
            textColor=colors.HexColor("#475569"), spaceAfter=10,
        ),
        "abstract_hdr": ParagraphStyle(
            "abstract_hdr", parent=base["Normal"], fontName="SansB", fontSize=9.5,
            textColor=colors.HexColor(NAVY), spaceAfter=3,
        ),
        "abstract_body": ParagraphStyle(
            "abstract_body", parent=base["Normal"], fontName="TimesR", fontSize=9.5, leading=13.5,
            textColor=colors.HexColor("#1E293B"), alignment=TA_JUSTIFY, spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="SansB", fontSize=12.5, leading=16,
            textColor=colors.HexColor(NAVY), spaceBefore=14, spaceAfter=6, keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="SansB", fontSize=10.6, leading=14,
            textColor=colors.HexColor(TEAL), spaceBefore=10, spaceAfter=4, keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="TimesR", fontSize=10.4, leading=15.0,
            textColor=colors.HexColor("#111827"), alignment=TA_JUSTIFY, spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base["Normal"], fontName="TimesR", fontSize=10.1, leading=14.4,
            textColor=colors.HexColor("#111827"), leftIndent=14, bulletIndent=5,
            alignment=TA_JUSTIFY, spaceAfter=4,
        ),
        "caption": ParagraphStyle(
            "caption", parent=base["Normal"], fontName="TimesI", fontSize=8.9, leading=12.2,
            textColor=colors.HexColor("#334155"), alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=10,
        ),
        "callout_title": ParagraphStyle(
            "callout_title", parent=base["Normal"], fontName="SansB", fontSize=9.6, leading=13,
            textColor=colors.HexColor(NAVY), spaceAfter=3,
        ),
        "callout_body": ParagraphStyle(
            "callout_body", parent=base["Normal"], fontName="TimesR", fontSize=9.7, leading=13.8,
            textColor=colors.HexColor("#1E293B"), alignment=TA_JUSTIFY,
        ),
        "code": ParagraphStyle(
            "code", parent=base["Normal"], fontName="MonoR", fontSize=7.9, leading=10.8,
            textColor=colors.HexColor("#0F172A"), leftIndent=4,
        ),
        "ref": ParagraphStyle(
            "ref", parent=base["Normal"], fontName="TimesR", fontSize=9.2, leading=12.8,
            textColor=colors.HexColor("#1E293B"), leftIndent=16, firstLineIndent=-16,
            alignment=TA_JUSTIFY, spaceAfter=4,
        ),
    }


def make_callout(title: str, paragraphs: List[str], styles: Dict[str, ParagraphStyle],
                 bg: str = CALLOUT_BG, border: str = NAVY) -> Table:
    content = [[Paragraph(title, styles["callout_title"])]]
    for p in paragraphs:
        content.append([Paragraph(p, styles["callout_body"])])
    tbl = Table(content, colWidths=[16.6 * cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
        ("LINEBEFORE", (0, 0), (0, -1), 3.2, colors.HexColor(border)),
        ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return tbl


def make_eq_box(eq_path: Path, eq_num: str, width_cm: float, styles: Dict[str, ParagraphStyle]) -> Table:
    from PIL import Image as PILImage
    with PILImage.open(eq_path) as im:
        w_px, h_px = im.size
    aspect = h_px / float(w_px)
    h_cm = min(2.3, width_cm * aspect)
    w_cm = h_cm / aspect
    img = RLImage(str(eq_path), width=w_cm * cm, height=h_cm * cm)
    num_p = Paragraph(f"({eq_num})", ParagraphStyle("eqn", fontName="TimesR", fontSize=9.8, alignment=TA_LEFT))
    tbl = Table([[img, num_p]], colWidths=[15.2 * cm, 1.4 * cm])
    tbl.setStyle(TableStyle([
        ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return tbl


def make_figure_block(fig_path: Path, caption: str, width_cm: float, styles: Dict[str, ParagraphStyle]) -> KeepTogether:
    from PIL import Image as PILImage
    with PILImage.open(fig_path) as im:
        w_px, h_px = im.size
    h_cm = width_cm * (h_px / float(w_px))
    img = RLImage(str(fig_path), width=width_cm * cm, height=h_cm * cm)
    img.hAlign = "CENTER"
    return KeepTogether([img, Paragraph(caption, styles["caption"])])


def make_styled_table(data: List[List[str]], col_widths_cm: List[float], styles: Dict[str, ParagraphStyle]) -> Table:
    hdr_style = ParagraphStyle("th", fontName="SansB", fontSize=8.4, leading=11, textColor=colors.white, alignment=TA_CENTER)
    cell_style = ParagraphStyle("td", fontName="TimesR", fontSize=8.6, leading=11.5, textColor=colors.HexColor("#111827"), alignment=TA_CENTER)
    cell_left = ParagraphStyle("tdl", fontName="TimesR", fontSize=8.5, leading=11.5, textColor=colors.HexColor("#111827"), alignment=TA_LEFT)

    rows = []
    for r_idx, row in enumerate(data):
        if r_idx == 0:
            rows.append([Paragraph(c, hdr_style) for c in row])
        else:
            r_cells = []
            for c_idx, c in enumerate(row):
                st = cell_left if c_idx == len(row) - 1 else cell_style
                r_cells.append(Paragraph(c, st))
            rows.append(r_cells)

    tbl = Table(rows, colWidths=[w * cm for w in col_widths_cm], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tbl


def make_header_footer(running_title: str, page_label: str):
    def on_page(canvas, doc):
        canvas.saveState()
        w, h = A4
        if doc.page > 1:
            canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
            canvas.setLineWidth(0.6)
            canvas.line(2.2 * cm, h - 1.65 * cm, w - 2.2 * cm, h - 1.65 * cm)
            canvas.setFont("SansR", 7.8)
            canvas.setFillColor(colors.HexColor("#64748B"))
            canvas.drawString(2.2 * cm, h - 1.45 * cm, running_title)
            canvas.drawRightString(w - 2.2 * cm, h - 1.45 * cm, "DOI: 10.5281/zenodo.25243998")
        # Footer
        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
        canvas.setLineWidth(0.5)
        canvas.line(2.2 * cm, 1.55 * cm, w - 2.2 * cm, 1.55 * cm)
        canvas.setFont("SansR", 7.8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(2.2 * cm, 1.15 * cm, "© 2026 Muhammed Yusuf Adın (CC BY 4.0) — 3D Toroidal Queen Graphs & Lean 4")
        canvas.drawRightString(w - 2.2 * cm, 1.15 * cm, f"{page_label} {doc.page}")
        canvas.restoreState()
    return on_page


# =============================================================================
# SHARED DISPLAY EQUATIONS (COMPUTER MODERN)
# =============================================================================
def build_all_equations() -> Dict[str, Path]:
    eqs = {
        "eq1_vertex": r"V(Q_N^3) = (\mathbb{Z}/N\mathbb{Z})^3 = \{0, 1, \dots, N-1\}^3, \qquad |V(Q_N^3)| = N^3",
        "eq2_edge": r"\{a, b\} \in E(Q_N^3) \ \Leftrightarrow \ \exists\, t \in \{1, \dots, N-1\},\ \exists\, v \in \{-1, 0, 1\}^3 \setminus \{\mathbf{0}\}:\ b \equiv a + t\cdot v \ (\mathrm{mod}\ N)",
        "eq3_diff": r"(\Delta x, \Delta y, \Delta z) = \left((x_2 - x_1)\ \mathrm{mod}\ N,\ (y_2 - y_1)\ \mathrm{mod}\ N,\ (z_2 - z_1)\ \mathrm{mod}\ N\right)",
        "eq4_alpha": r"\alpha(Q_N^3) = \max\left\{\,|I| : I \subseteq V(Q_N^3),\ \forall\, a \neq b \in I,\ \{a, b\} \notin E(Q_N^3)\,\right\}",
        "eq5_upper": r"\alpha(Q_N^3) \leq N^2 \qquad (\mathrm{her\ } z\mathrm{-ekseninde\ en\ fazla\ } 1 \mathrm{\ vezir})",
        "eq5_upper_en": r"\alpha(Q_N^3) \leq N^2 \qquad (\mathrm{at\ most\ } 1 \mathrm{\ queen\ per\ } z\mathrm{-axis\ line})",
        "eq6_aut": r"|\mathrm{Aut}(Q_N^3)| \geq |(\mathbb{Z}/N\mathbb{Z})^3 \rtimes B_3| = 48\,N^3",
        "eq7_cone": r"C_N = \left\{(x_2, y_2, z_2) \in V(Q_N^3) \setminus \mathcal{N}[\mathbf{0}] : 0 \leq x_2 \leq y_2 \leq z_2 \leq \lfloor N/2 \rfloor\right\}",
        "eq8_sat": r"Q_{0,0,0} = \top, \quad \bigwedge_{\{u,v\} \in E} (\neg Q_u \vee \neg Q_v), \quad \sum_{v \in V \setminus \mathcal{N}[\mathbf{0}]} Q_v \geq k - 1",
        "eq9_lattice": r"S_{a,b}(N) = \left\{(x,\ y,\ (ax + by)\ \mathrm{mod}\ N) : x, y \in \mathbb{Z}/N\mathbb{Z}\right\}, \qquad |S_{a,b}(N)| = N^2",
        "eq10_cond": r"\gcd\left(a v_x + b v_y - v_z,\ N\right) = 1 \qquad \forall\, (v_x, v_y, v_z) \in \{-1,0,1\}^3,\ (v_x, v_y) \neq (0,0)",
        "eq11_exact": r"\gcd(N, 210) = 1 \ \Rightarrow \ \alpha(Q_N^3) = N^2 \qquad \left(a = 2,\ b = 5,\ 210 = 2 \cdot 3 \cdot 5 \cdot 7\right)",
    }
    return {k: render_equation(k, v, fontsize=13) for k, v in eqs.items()}


# =============================================================================
# BUILD TURKISH JOURNAL-GRADE PDF
# =============================================================================
def build_turkish_pdf(eqs: Dict[str, Path], figs: Dict[str, Path]) -> Path:
    out_pdf = PAPER_DIR / "Toroidal_3D_Queens_TR.pdf"
    styles = build_styles()
    doc = SimpleDocTemplate(
        str(out_pdf), pagesize=A4,
        leftMargin=2.2 * cm, rightMargin=2.2 * cm,
        topMargin=2.1 * cm, bottomMargin=2.0 * cm,
        title="Üç Boyutlu Torus Vezir Çizgelerinde Bağımsızlık Sayısının Hibrit Arama ve Lean 4 Biçimsel Doğrulaması ile Keşfi",
        author="Muhammed Yusuf Adın",
    )

    story = []
    story.append(Paragraph("ARAŞTIRMA MAKALESİ  |  KOMBİNATORİK ÇİZGE TEORİSİ & BİÇİMSEL DOĞRULAMA", styles["journal_kicker"]))
    story.append(Paragraph(
        "Üç Boyutlu Torus Vezir Çizgelerinde (<i>Q</i><sub><i>N</i></sub><sup>3</sup>) Maksimum Bağımsız Vezir Sayısının "
        "Hibrit Modüler-SAT Arama ve Lean 4 Biçimsel Doğrulaması ile Keşfi",
        styles["title"],
    ))
    story.append(Paragraph("Muhammed Yusuf Adın", styles["author"]))
    story.append(Paragraph(
        "Bağımsız Lise Araştırmacısı  •  Tarih: 15 Aralık 2026  •  "
        "Açık Kaynak Veri & Lean 4 Sertifika Arşivi: <b>DOI 10.5281/zenodo.25243998</b>",
        styles["affil"],
    ))

    # Abstract box
    story.append(make_callout(
        "ÖZET",
        [
            "Klasik <i>N</i>-Vezir probleminin üç boyutlu ayrık torus (<b>Z</b>/<i>N</i><b>Z</b>)<sup>3</sup> üzerindeki "
            "genellemesi olan <b>3B Torus Vezir Çizgesi</b> <i>Q</i><sub><i>N</i></sub><sup>3</sup>, eksen, yüzey köşegeni "
            "ve uzay köşegeni boyunca modüler sarmalama kurallarıyla tanımlanan 13 doğrusal tehdit yönüne sahiptir. "
            "Bu çalışmada, <i>Q</i><sub><i>N</i></sub><sup>3</sup> çizgesindeki maksimum bağımsız küme boyutu "
            "<i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) hem kuramsal (modüler kafes teoremi) hem de bilgisayar "
            "destekli hibrit keşif yöntemleriyle incelenmiştir. Geliştirilen <b>discovery_56h.py</b> mimarisi; "
            "1B/2B modüler afin şablon taraması, (<i>N</i>−1)→<i>N</i> örüntü aktarımı, bitmask tabanlı 1-2 takaslı "
            "Yinelenen Yerel Arama (ILS), öteleme + oktahedral <i>B</i><sub>3</sub> kanonik koni simetri kırması "
            "(48<i>N</i><sup>3</sup> kata kadar arama uzayı indirgemesi) ve 8 çekirdekli Paralel Z3 SAT/PB çözücüsünü "
            "tek bir boru hattında birleştirmektedir.",
            "Deneysel koşular sonucunda küçük boyutlarda kesin değerler <i>α</i>(<i>Q</i><sub>3</sub><sup>3</sup>)=1, "
            "<i>α</i>(<i>Q</i><sub>4</sub><sup>3</sup>)=4 ve <i>α</i>(<i>Q</i><sub>5</sub><sup>3</sup>)=7 "
            "UNSAT kanıtlarıyla kilitlenmiş; zorlu alt-kuadratik rejimde ise <i>α</i>(<i>Q</i><sub>6</sub><sup>3</sup>)≥8, "
            "<i>α</i>(<i>Q</i><sub>7</sub><sup>3</sup>)≥19, <i>α</i>(<i>Q</i><sub>8</sub><sup>3</sup>)≥26 ve "
            "<i>α</i>(<i>Q</i><sub>9</sub><sup>3</sup>)≥27 doğrulanmış tanıkları keşfedilmiştir. Ayrıca "
            "gcd(<i>N</i>, 210)=1 koşulunu sağlayan her <i>N</i> için <i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>)=<i>N</i><sup>2</sup> "
            "kesin teoremi ispatlanmış ve <i>N</i>∈{3,…,10} aralığının neden özel bir alt-kuadratik geçiş bölgesi "
            "oluşturduğu açıklanmıştır. Üretilen <b>20 adet kendi kendine yeten Lean 4 (v4.37.0) sertifikasının tamamı</b>, "
            "sıfır <font name='MonoR'>sorry</font> ve sıfır dış aksiyom ile saf çekirdek indirgemesi "
            "(<font name='MonoR'>by decide</font>) üzerinden <b>exit_code = 0</b> ile biçimsel olarak onaylanmıştır.",
            "<b>Anahtar Kelimeler:</b> 3B Torus Vezir Çizgesi, Bağımsızlık Sayısı, Modüler Aritmetik, "
            "Simetri Kırma, Paralel Z3 SAT Çözücü, Lean 4 Biçimsel Doğrulama."
        ],
        styles, bg="#F8FAFC", border=NAVY
    ))
    story.append(Spacer(1, 0.35 * cm))

    # Section 1
    story.append(Paragraph("1. Giriş ve Problemin Sezgisel Mantığı", styles["h1"]))
    story.append(Paragraph(
        "Satranç tahtasında birbirini tehdit etmeyen en fazla sayıda vezir yerleştirme problemi, 19. yüzyıldan bu yana "
        "kombinatorik çizge teorisinin ve algoritmik karmaşıklığın en köklü problemlerinden biridir. İki boyutlu standart "
        "<i>N</i>×<i>N</i> tahtada köşegenler kenarlarda son bulurken, <b>torus (simit yüzeyi)</b> topolojisinde tahtanın "
        "sağ kenarı sol kenarına, üst kenarı alt kenarına bağlanır. Bu yapı üç boyuta taşındığında, elimizde kenar uzunluğu "
        "<i>N</i> olan ve her üç eksende de kendi üzerine kapanan bir <i>N</i>×<i>N</i>×<i>N</i> küpü — matematiksel adıyla "
        "<b>üç boyutlu ayrık torus</b> (<b>Z</b>/<i>N</i><b>Z</b>)<sup>3</sup> — oluşur.",
        styles["body"],
    ))
    story.append(make_callout(
        "SOMUT SEZGİ (Jüri ve Lise Düzeyi Anlatım): 3B Torus Ne Demektir?",
        [
            "Eski bilgisayar oyunlarındaki <i>Pac-Man</i> mantığını üç boyutta düşünün: Bir vezir küpün sağ duvarından "
            "dışarı çıktığında anında sol duvardan aynı yükseklikte içeri girer; tavandan çıktığında tabandan çıkar. "
            "Matematikte bu sarmalama işlemi tam olarak <b>modüler aritmetik (mod N)</b> ile ifade edilir. "
            "Küpün duvarları ortadan kalktığı için hiçbir kare diğerinden 'köşede' veya 'ortada' değildir — tüm "
            "<i>N</i><sup>3</sup> kare geometrik olarak tamamen özdeştir (köşe-geçişli simetri)."
        ],
        styles, bg=CALLOUT_BG, border=TEAL
    ))
    story.append(Spacer(1, 0.25 * cm))
    story.append(Paragraph(
        "Bu çalışmanın temel motivasyonu iki yönlüdür: (i) literatürde ve OEIS kayıtlarında <i>N</i>=7, 8, 9 gibi orta "
        "boyutlarda yüksek kaliteli, bağımsız olarak doğrulanmış 3B torus vezir tanıklarının eksikliği; (ii) bilgisayar "
        "destekli keşiflerde yazılım hatası riskini sıfıra indirmek için her yeni rekorun <b>Lean 4 ispat asistanı</b> "
        "tarafından matematiksel kesinlikle sertifikalandırılmasıdır.",
        styles["body"],
    ))

    # Section 2
    story.append(Paragraph("2. Matematiksel Çizge Modeli ve 13 Tehdit Doğrultusu", styles["h1"]))
    story.append(Paragraph(
        "<i>N</i> ≥ 3 pozitif tam sayısı için <b>3B Torus Vezir Çizgesi</b> <i>Q</i><sub><i>N</i></sub><sup>3</sup> = (<i>V</i>, <i>E</i>), "
        "aşağıdaki köşe kümesi üzerinde tanımlanır:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq1_vertex"], "1", 11.5, styles))
    story.append(Paragraph(
        "Üç boyutlu bir vezir, bulunduğu kareden <i>x</i>, <i>y</i> ve <i>z</i> koordinatlarının her birini bağımsız olarak "
        "−1, 0 veya +1 artırarak hareket edebilir. Sıfır vektörü (0, 0, 0) hariç tutulduğunda 3<sup>3</sup> − 1 = 26 yön elde "
        "edilir; zıt yönler (<i>v</i> ve −<i>v</i>) aynı doğruyu ürettiğinden, her kareden geçen tam <b>26 / 2 = 13 adet "
        "torus doğrusu</b> vardır. İki farklı kare <i>a</i> = (<i>x</i><sub>1</sub>, <i>y</i><sub>1</sub>, <i>z</i><sub>1</sub>) "
        "ve <i>b</i> = (<i>x</i><sub>2</sub>, <i>y</i><sub>2</sub>, <i>z</i><sub>2</sub>) arasında bir tehdit kenarı bulunması şu "
        "modüler doğrusal denklemle tanımlanır:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq2_edge"], "2", 14.5, styles))
    story.append(Paragraph(
        "Modüler fark vektörünü (Δ<i>x</i>, Δ<i>y</i>, Δ<i>z</i>) biçiminde tanımladığımızda:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq3_diff"], "3", 13.8, styles))
    story.append(Paragraph(
        "İki vezirin birbirini tehdit etme (çakışma) koşulu, bu üç fark bileşeninin aşağıdaki üç geometrik aileden "
        "herhangi birine düşmesine tamamen denktir:",
        styles["body"],
    ))
    story.append(Paragraph(
        "• <b>3 Eksen Doğrusu (Kale Hareketi):</b> İki koordinat farkı sıfırdır — "
        "(Δ<i>y</i> = 0 ∧ Δ<i>z</i> = 0) ∨ (Δ<i>x</i> = 0 ∧ Δ<i>z</i> = 0) ∨ (Δ<i>x</i> = 0 ∧ Δ<i>y</i> = 0).",
        styles["bullet"],
    ))
    story.append(Paragraph(
        "• <b>6 Yüzey Köşegeni (Fil Hareketi):</b> Bir koordinat farkı sıfırdır, diğer iki fark ya eşittir ya da "
        "mod <i>N</i>'de toplamları sıfırdır (örneğin Δ<i>z</i> = 0 ve Δ<i>x</i> = Δ<i>y</i> veya (Δ<i>x</i>+Δ<i>y</i>) mod <i>N</i> = 0).",
        styles["bullet"],
    ))
    story.append(Paragraph(
        "• <b>4 Uzay Köşegeni (Küp Köşegeni):</b> Üç koordinat farkının tamamı aynı mutlak modüler adıma sahiptir — "
        "Δ<i>x</i> = Δ<i>y</i> = Δ<i>z</i> veya iki bileşen eşit olup üçüncüsü bunların mod <i>N</i>'de toplamsal tersidir.",
        styles["bullet"],
    ))
    story.append(Spacer(1, 0.15 * cm))
    story.append(make_figure_block(
        figs["fig1"],
        "<b>Şekil 1.</b> (a) N = 5 torus tahtasında bir vezirin ana ve ters köşegen tehditlerinin kenarlardan mod 5 "
        "kuralıyla kesintisiz sarmalanması. (b) 3B uzayda orijinden geçen 13 vezir tehdit doğrultusu: 3 eksen (mavi), "
        "6 yüzey köşegeni (kesikli yeşil) ve 4 uzay köşegeni (kırmızı).",
        15.8, styles
    ))
    story.append(Paragraph(
        "Bu çizge üzerinde aradığımız temel kombinatorik değişmez, aralarında hiçbir kenar bulunmayan en büyük köşe "
        "kümesinin büyüklüğü olan <b>bağımsızlık sayısıdır</b>:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq4_alpha"], "4", 13.5, styles))

    # Section 3: Theoretical Bounds & Modular Lattice Theorem
    story.append(Paragraph("3. Kuramsal Üst Sınır ve Modüler Kafes Teoremi", styles["h1"]))
    story.append(Paragraph(
        "<b>Önerme 1 (Güvercin Yuvası Üst Sınırı).</b> Her <i>N</i> ≥ 1 için 3B torus vezir çizgesinin bağımsızlık "
        "sayısı <i>N</i><sup>2</sup> değerini aşamaz:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq5_upper"], "5", 11.2, styles))
    story.append(Paragraph(
        "<i>İspat (Sezgisel ve Kesin):</i> Küpün tabanındaki her (<i>x</i>, <i>y</i>) ∈ {0,…,<i>N</i>−1}<sup>2</sup> "
        "noktasının üzerinde yükselen dikey <i>z</i>-sütunu <i>L</i><sub><i>x</i>,<i>y</i></sub> = {(<i>x</i>, <i>y</i>, <i>z</i>) : "
        "0 ≤ <i>z</i> < <i>N</i>} bir eksen tehdit doğrusudur ve <i>N</i><sup>2</sup> adet ayrık sütun tüm küpü kaplar. "
        "Her sütunda en fazla 1 vezir bulunabileceğinden <i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) ≤ <i>N</i><sup>2</sup> "
        "olmak zorundadır. □",
        styles["body"],
    ))
    story.append(Paragraph(
        "Peki bu <i>N</i><sup>2</sup> üst sınırına ne zaman tam olarak ulaşılabilir? Aşağıdaki kuramsal sonuç, "
        "modüler doğrusal kafeslerin ne zaman kusursuz (sıfır çakışmalı) bir yerleşim ürettiğini kesin olarak karakterize eder.",
        styles["body"],
    ))
    story.append(make_callout(
        "TEOREM 1 (Kuadratik Rejim İçin Modüler Kafes Teoremi)",
        [
            "Sabit <i>a</i>, <i>b</i> ∈ <b>Z</b>/<i>N</i><b>Z</b> katsayıları için 2B modüler afin kafes kümesini "
            "<i>S</i><sub><i>a</i>,<i>b</i></sub>(<i>N</i>) = {(<i>x</i>, <i>y</i>, (<i>ax</i> + <i>by</i>) mod <i>N</i>) : "
            "<i>x</i>, <i>y</i> ∈ <b>Z</b>/<i>N</i><b>Z</b>} olarak tanımlayalım. Bu kümenin tam <i>N</i><sup>2</sup> "
            "elemanlı geçerli bir bağımsız vezir kümesi olması için gerek ve yeter koşul, (<i>v</i><sub><i>x</i></sub>, "
            "<i>v</i><sub><i>y</i></sub>) ≠ (0, 0) olan tüm <i>v</i> ∈ {−1, 0, 1}<sup>3</sup> yönleri için "
            "gcd(<i>a v</i><sub><i>x</i></sub> + <i>b v</i><sub><i>y</i></sub> − <i>v</i><sub><i>z</i></sub>, <i>N</i>) = 1 "
            "olmasıdır. Özel olarak (<i>a</i>, <i>b</i>) = (2, 5) seçildiğinde bu 12 lineer form "
            "{1, 2, 3, 4, 5, 6, 7, 8, −2, −3, −4} değerlerini alır; bunların asal çarpanları yalnızca {2, 3, 5, 7} "
            "kümesindedir. Dolayısıyla <b>gcd(<i>N</i>, 210) = 1</b> olan her <i>N</i> için (örneğin <i>N</i> = 11, 13, 17, 19, …) "
            "<b><i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) = <i>N</i><sup>2</sup></b> kesin olarak sağlanır!"
        ],
        styles, bg=THEOREM_BG, border=NAVY
    ))
    story.append(Spacer(1, 0.15 * cm))
    story.append(make_eq_box(eqs["eq9_lattice"], "6", 13.8, styles))
    story.append(make_eq_box(eqs["eq10_cond"], "7", 14.2, styles))
    story.append(make_eq_box(eqs["eq11_exact"], "8", 13.5, styles))
    story.append(make_callout(
        "BU TEOREM NEDEN N = 7, 8, 9 BOYUTLARINI KRİTİK KILAR?",
        [
            "210 = 2 × 3 × 5 × 7 olduğundan, 3 ile 10 arasındaki <b>her bir <i>N</i> sayısı</b> (3, 4, 5, 6, 7, 8, 9, 10) "
            "210 ile ortak bir asal çarpana sahiptir! Bu yüzden <i>N</i> ≤ 10 boyutlarında hiçbir tekil 2B modüler "
            "düzlem <i>N</i><sup>2</sup> vezir sığdıramaz ve problem saf cebirden çıkıp yüksek karmaşıklıklı "
            "<b>alt-kuadratik kombinatorik paketleme</b> problemine dönüşür. Çalışmamız tam olarak bu en zorlu "
            "<i>N</i> = 3…9 geçiş bölgesini hedef almaktadır."
        ],
        styles, bg="#FFFBEB", border=AMBER
    ))

    # Section 4: Hybrid Methodology & Symmetry Breaking
    story.append(Paragraph("4. Hibrit Keşif Mimarisi ve Simetri Kırma", styles["h1"]))
    story.append(Paragraph(
        "<i>N</i> = 7 (343 kare), <i>N</i> = 8 (512 kare) ve <i>N</i> = 9 (729 kare) boyutlarında doğrudan kaba kuvvet "
        "araması 2<sup>729</sup> ≈ 10<sup>219</sup> olasılık uzayı nedeniyle imkânsızdır. Bu engeli aşmak için "
        "<b>discovery_56h.py</b> sistemi beş katmanlı bir mimariyle tasarlanmıştır (Şekil 2).",
        styles["body"],
    ))
    story.append(make_figure_block(
        figs["fig6"],
        "<b>Şekil 2.</b> Uçtan uca otomatik keşif, bağımsız doğrulama, Lean 4 biçimsel sertifika üretimi ve Zenodo "
        "arşivleme boru hattı (discovery_56h.py).",
        16.2, styles
    ))

    story.append(Paragraph("4.1. Öteleme ve Oktahedral B₃ Kanonik Koni Simetri Kırması", styles["h2"]))
    story.append(Paragraph(
        "3B torus çizgesi <i>Q</i><sub><i>N</i></sub><sup>3</sup>, <i>N</i><sup>3</sup> adet torus ötelemesi ile orijini "
        "sabit bırakan 48 elemanlı işaretli eksen permütasyon grubunun (oktahedral grup <i>B</i><sub>3</sub>: "
        "3! = 6 eksen sıralaması × 2<sup>3</sup> = 8 işaret çevirmesi) yarı-direkt çarpımı altında değişmezdir:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq6_aut"], "9", 11.2, styles))
    story.append(Paragraph(
        "Bu dev simetri grubunu çözüm kaybı olmadan (<i>%100 sağlam</i> biçimde) kırmak için iki aşamalı kısıtlama "
        "uygulanmıştır: (1) Öteleme geçişliliği gereği ilk vezir daima (0, 0, 0) noktasına sabitlenir; bu tek hamle "
        "orijinin tehdit gölgesindeki tüm kareleri anında eler (<i>N</i> = 7 için 79 kare, yani %23,0). (2) <i>k</i> ≥ 2 "
        "için kalan vezirler arasında <i>B</i><sub>3</sub>-yörünge temsilcisi sözlük sırasına göre en küçük olan vezir, "
        "uygun bir <i>B</i><sub>3</sub> otomorfizması ile şu <b>kanonik oktahedral koni</b> içine taşınabilir:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq7_cone"], "10", 14.2, styles))
    story.append(Paragraph(
        "Böylece SAT çözücü, birbirinin döndürülmüş veya yansıtılmış kopyası olan eşdeğer dalları tekrar tekrar "
        "taramaz: örneğin <i>N</i> = 7 için arama uzayı <b>48 × 343 = 16.464 kat</b>, <i>N</i> = 8 için "
        "<b>48 × 512 = 24.576 kat</b> daraltılır (Şekil 3). Ardından kalan aktif hücreler üzerinde ikili çakışma "
        "tümceleri ve doğal kardinalite kısıtı 8 çekirdekli Paralel Z3 çözücüsüne aktarılır:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq8_sat"], "11", 14.5, styles))
    story.append(make_figure_block(
        figs["fig2"],
        "<b>Şekil 3.</b> (a) N = 7 torus tahtasında (0,0,0) sabitlemesiyle elenen 79 hücre (%23,0), kalan 264 aday "
        "hücre ve ikinci vezir için yalnızca 10 yörüngeye indirgenen kanonik B₃ konisi. (b) C₇ konisinin 3B uzaydaki "
        "10 kesin temsilci noktası (0 ≤ x₂ ≤ y₂ ≤ z₂ ≤ 3).",
        15.8, styles
    ))

    story.append(Paragraph("4.2. Hibrit Modüler Ön-Arama ve 1-2 Takaslı Yerel Arama (ILS)", styles["h2"]))
    story.append(Paragraph(
        "Paralel Z3 ağır aramaya geçmeden önce her <i>N</i> boyutu için saniyeler içinde dört modüler tohum ailesi "
        "taranır: (i) 1B doğrusal eğriler (<i>x</i>, <i>ax</i> mod <i>N</i>, <i>bx</i> mod <i>N</i>), (ii) 2B afin "
        "düzlemler (<i>x</i>, <i>y</i>, (<i>ax</i>+<i>by</i>) mod <i>N</i>), (iii) hiperdüzlem kosetleri "
        "(<i>ax</i>+<i>by</i>+<i>cz</i> ≡ 0 mod <i>N</i>) ve (iv) bir önceki <i>N</i>−1 boyutunun en iyi tanığının "
        "mod <i>N</i> uzayına aktarımı. Bu tohumlar, en az bloklama dereceli açgözlü genişletme ve <b>1-vezir-çıkar / "
        "2-vezir-ekle (1-2 swap)</b> tabanlı Yinelenen Yerel Arama (ILS) ile iyileştirilerek Z3 doğrudan "
        "<i>k</i><sub>best</sub> + 1 seviyesinden başlatılır.",
        styles["body"],
    ))

    # Section 5: Experimental Results
    story.append(Paragraph("5. Deneysel Sonuçlar ve Görsel Analiz (N = 3 … 9)", styles["h1"]))
    story.append(Paragraph(
        "8 iş parçacıklı Paralel Z3 (v5.5.0) ve hibrit ön-arama motoru ile elde edilen tüm sonuçlar, önce Z3'ten "
        "tamamen bağımsız saf Python doğrulayıcısından geçirilmiş, ardından otomatik üretilen Lean 4 (v4.37.0) "
        "sertifikaları ile <b>sıfır hata (exit_code = 0)</b> alınarak onaylanmıştır (Tablo 1).",
        styles["body"],
    ))

    table_tr = [
        ["Boyut (N)", "Hücre (N³)", "Bulunan α(Q_N³)", "Kanıt Durumu", "Doluluk (k/N²)", "Keşif Kaynağı & Süre", "Lean 4 (v4.37.0)"],
        ["3", "27", "<b>1</b>", "Kesin (UNSAT)", "%11,1", "Orijin + Z3 UNSAT (0,00s)", "exit=0 (Verify_N3_k1)"],
        ["4", "64", "<b>4</b>", "Kesin (UNSAT)", "%25,0", "Mod2D + Z3 UNSAT (0,44s)", "exit=0 (Verify_N4_k4)"],
        ["5", "125", "<b>7</b>", "Kesin (UNSAT)", "%28,0", "Mod1D + Z3 UNSAT (0,30s)", "exit=0 (Verify_N5_k7)"],
        ["6", "216", "<b>8+</b>", "Alt Sınır", "%22,2", "N=5→6 Aktarım (0,08s)", "exit=0 (Verify_N6_k8)"],
        ["7", "343", "<b>19+</b>", "Alt Sınır", "%38,8", "Paralel Z3 (1743,08s)", "exit=0 (Verify_N7_k19)"],
        ["8", "512", "<b>26+</b>", "Alt Sınır", "%40,6", "Modüler + ILS (0,64s)", "exit=0 (Verify_N8_k26)"],
        ["9", "729", "<b>27+</b>", "Alt Sınır", "%33,3", "N=8→9 Aktarım (0,11s)", "exit=0 (Verify_N9_k27)"],
    ]
    story.append(make_styled_table(table_tr, [1.5, 1.5, 2.0, 2.2, 1.9, 3.8, 3.7], styles))
    story.append(Paragraph(
        "<b>Tablo 1.</b> N = 3…9 boyutlarında keşfedilen kesin değerler ve doğrulanmış alt sınırlar. Toplam 20 ara ve "
        "nihai Lean 4 sertifikasının tamamı <font name='MonoR'>TOTAL=20, FAILED=0</font> sonucuyla derlenmiştir.",
        styles["caption"],
    ))

    story.append(make_figure_block(
        figs["fig3"],
        "<b>Şekil 4.</b> Doğrulanmış en iyi vezir yerleşimlerinin 3B uzayda görselleştirilmesi: (sol) N = 5, k = 7 "
        "(kesin maksimum), (orta) N = 7, k = 19 (Paralel Z3 keşfi), (sağ) N = 8, k = 26 (Modüler + ILS keşfi). "
        "Renk tonu z-katman yüksekliğini, dikey noktalı çizgiler taban izdüşümünü göstermektedir.",
        16.2, styles
    ))
    story.append(make_figure_block(
        figs["fig4"],
        "<b>Şekil 5.</b> Jüri ve hakemlerin doğrudan inceleyebilmesi için N = 7 (k = 19, üst sıra) ve N = 8 "
        "(k = 26, alt sıra) yerleşimlerinin tüm z-katmanı kesit haritaları. Her katmanın üstündeki parantez içi sayı "
        "o katmandaki vezir adedini gösterir.",
        16.4, styles
    ))
    story.append(make_figure_block(
        figs["fig5"],
        "<b>Şekil 6.</b> (a) N = 3…9 için keşfedilen α(Q_N³) değerlerinin N² güvercin yuvası üst sınırı ve Teorem 1 "
        "gereği kesin α(Q_11³) = 121 noktası ile karşılaştırılması. (b) Katman başına doluluk oranı k/N² (%) ve "
        "Lean 4 çekirdek doğrulama süreleri (1,49s – 1,90s).",
        15.8, styles
    ))

    story.append(Paragraph(
        "<b>Örüntü Gözlemleri:</b> Şekil 6(b)'de dikkat çeken en önemli bulgu, <i>N</i> = 6 (%22,2) ve <i>N</i> = 9 (%33,3) "
        "gibi 3'ün katı olan boyutlarda doluluk oranının komşu boyutlara (<i>N</i> = 5: %28,0; <i>N</i> = 7: %38,8; "
        "<i>N</i> = 8: %40,6) kıyasla belirgin biçimde düşmesidir. Bunun matematiksel nedeni, mod 3'te sıfırdan farklı "
        "her adımın {+1, −1} kümesine çökmesi ve 3'ün katı boyutlarda kısa periyotlu 3-çevrimli tehdit çakışmalarının "
        "kafes paketleme yoğunluğunu sıkılaştırmasıdır. Öte yandan <i>N</i> = 7'de hibrit ön-arama 0,16 saniyede "
        "<i>k</i> = 17'ye ulaşmış, ardından Paralel Z3 önce <i>k</i> = 18'i (33,4 dk), sonra <b><i>k</i> = 19'u (29,1 dk)</b> "
        "bularak hibrit mimarinin saf yerel aramayı nasıl aştığını kanıtlamıştır.",
        styles["body"],
    ))

    # Section 6: Formal Verification in Lean 4
    story.append(Paragraph("6. Lean 4 ile %100 Biçimsel Doğrulama ve Tekrarlanabilirlik", styles["h1"]))
    story.append(Paragraph(
        "Bilgisayar destekli matematikte bir çözücünün ürettiği tanığın güvenilirliği, çözücünün kendisinden bağımsız "
        "biçimsel bir çekirdek tarafından doğrulanmasıyla garanti altına alınır. Sistemimiz her yeni SAT rekorunda "
        "dış kütüphane (Mathlib) gerektirmeyen, saf Lean 4 çekirdeğinde çalışan kendi kendine yeten bir "
        "<font name='MonoR'>Verify_N{N}_k{k}.lean</font> dosyası üretir. Aşağıda çekirdek teorem yapısı özetlenmiştir:",
        styles["body"],
    ))

    code_box = Table([[Paragraph(
        "structure Coord3D where x : Nat; y : Nat; z : Nat deriving DecidableEq, BEq, Repr<br/>"
        "def modDiff (n a b : Nat) : Nat := (b + n - a) % n<br/>"
        "def isValidPlacement (n : Nat) (coords : List Coord3D) : Bool :=<br/>"
        "&nbsp;&nbsp;coords.all (inBounds n) &amp;&amp; checkPairs n coords<br/>"
        "theorem record_N7_k19_count : coords.length = 19 := by decide<br/>"
        "theorem record_N7_k19_valid : isValidPlacement 7 coords = true := by decide",
        styles["code"]
    )]], colWidths=[16.6 * cm])
    code_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(code_box)
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        "Tüm 20 sertifika <b>Lean v4.37.0</b> ile tek tek derlenmiş; hiçbir dosyada <font name='MonoR'>sorry</font>, "
        "<font name='MonoR'>axiom</font> veya <font name='MonoR'>native_decide</font> kullanılmadan "
        "<b>TOTAL = 20, FAILED = 0</b> sonucu alınmıştır. En büyük sertifika olan "
        "<font name='MonoR'>Verify_N9_k27.lean</font> yalnızca 1,90 saniyede çekirdekten geçmektedir. "
        "Kod, ham JSON tanıkları ve tüm Lean 4 sertifikaları açık bilim ilkeleri gereği MIT lisansıyla GitHub'da "
        "(https://github.com/EthYusuf/toroidal-3d-queens-lean) ve kalıcı Zenodo arşivinde "
        "(<b>https://doi.org/10.5281/zenodo.25243998</b>) yayınlanmıştır.",
        styles["body"],
    ))

    # Section 7: Conclusion & Future Work
    story.append(Paragraph("7. Sonuç ve Gelecek Çalışmalar", styles["h1"]))
    story.append(Paragraph(
        "Bu çalışmada, 3B torus vezir çizgeleri <i>Q</i><sub><i>N</i></sub><sup>3</sup> için hem kuramsal hem de "
        "biçimsel olarak doğrulanmış hesaplamalı bir çerçeve ortaya konulmuştur. Teorem 1 ile gcd(<i>N</i>, 210) = 1 "
        "koşulu altında <i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) = <i>N</i><sup>2</sup> eşitliği ispatlanmış, "
        "alt-kuadratik geçiş bölgesindeki <i>N</i> = 3…9 boyutları için kesin değerler (1, 4, 7) ve Lean 4 onaylı "
        "güçlü alt sınırlar (8+, 19+, 26+, 27+) üretilmiştir. Gelecek çalışmalarda, <i>N</i> = 6 ve <i>N</i> = 7 "
        "için ek simetri kırma (satır/katman sözlük sıralaması) ve küp-parçalama (cube-and-conquer) paralel SAT "
        "stratejileriyle kesin UNSAT üst sınırlarının kilitlenmesi, ayrıca <i>N</i> = 8, 9, 10 için daha yüksek "
        "yoğunluklu modüler-hibrit tanıkların araştırılması hedeflenmektedir.",
        styles["body"],
    ))

    # References
    story.append(Paragraph("Kaynakça", styles["h1"]))
    refs_tr = [
        "[1] Adın, M. Y. (2026). <i>Formal Discovery of Lower Bounds for Toroidal 3D Queen Graphs via Hybrid Search and Lean 4 Verification</i> (v1.0.0) [Yazılım ve Veri Seti]. Zenodo. https://doi.org/10.5281/zenodo.25243998",
        "[2] Bell, J., & Stevens, B. (2009). A survey of known results and research areas for <i>n</i>-queens. <i>Discrete Mathematics</i>, 309(1), 1–31.",
        "[3] Klarner, D. A. (1967). The problem of reflecting queens. <i>The American Mathematical Monthly</i>, 74(8), 953–955.",
        "[4] de Moura, L., & Bjørner, N. (2008). Z3: An Efficient SMT Solver. <i>Tools and Algorithms for the Construction and Analysis of Systems (TACAS)</i>, LNCS 4963, 337–340.",
        "[5] de Moura, L., & Ullrich, S. (2021). The Lean 4 Theorem Prover and Programming Language. <i>Automated Deduction – CADE 28</i>, LNCS 12699, 625–635.",
        "[6] OEIS Foundation Inc. (2026). <i>The On-Line Encyclopedia of Integer Sequences</i> (3D Queens & Toroidal Independence Sequences). https://oeis.org",
    ]
    for r in refs_tr:
        story.append(Paragraph(r, styles["ref"]))

    doc.build(
        story,
        onFirstPage=make_header_footer("3B Torus Vezir Çizgeleri ve Lean 4 Doğrulaması", "Sayfa"),
        onLaterPages=make_header_footer("3B Torus Vezir Çizgeleri ve Lean 4 Doğrulaması", "Sayfa"),
    )
    return out_pdf


# =============================================================================
# BUILD ENGLISH JOURNAL-GRADE PDF
# =============================================================================
def build_english_pdf(eqs: Dict[str, Path], figs: Dict[str, Path]) -> Path:
    out_pdf = PAPER_DIR / "Toroidal_3D_Queens_EN.pdf"
    styles = build_styles()
    doc = SimpleDocTemplate(
        str(out_pdf), pagesize=A4,
        leftMargin=2.2 * cm, rightMargin=2.2 * cm,
        topMargin=2.1 * cm, bottomMargin=2.0 * cm,
        title="Formal Discovery of Lower Bounds for Toroidal 3D Queen Graphs via Hybrid Search and Lean 4 Verification",
        author="Muhammed Yusuf Adın",
    )

    story = []
    story.append(Paragraph("RESEARCH ARTICLE  |  COMBINATORIAL GRAPH THEORY & FORMAL VERIFICATION", styles["journal_kicker"]))
    story.append(Paragraph(
        "Formal Discovery of Lower Bounds for Toroidal 3D Queen Graphs (<i>Q</i><sub><i>N</i></sub><sup>3</sup>) "
        "via Hybrid Modular-SAT Search and Lean 4 Verification",
        styles["title"],
    ))
    story.append(Paragraph("Muhammed Yusuf Adın", styles["author"]))
    story.append(Paragraph(
        "Independent High School Researcher  •  Date: December 15, 2026  •  "
        "Open-Source Code & Lean 4 Certificate Archive: <b>DOI 10.5281/zenodo.25243998</b>",
        styles["affil"],
    ))

    story.append(make_callout(
        "ABSTRACT",
        [
            "The <b>3D Toroidal Queen Graph</b> <i>Q</i><sub><i>N</i></sub><sup>3</sup> generalizes the classical "
            "<i>N</i>-Queens problem to the discrete three-dimensional torus (<b>Z</b>/<i>N</i><b>Z</b>)<sup>3</sup>, "
            "where queens attack along 13 modular wrap-around lines (3 axes, 6 face diagonals, and 4 space diagonals). "
            "In this paper, we investigate the independence number <i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) "
            "through both algebraic lattice theory and an automated hybrid discovery pipeline (<b>discovery_56h.py</b>). "
            "Our computational framework integrates 1D/2D modular affine warm-starts, (<i>N</i>−1)→<i>N</i> pattern "
            "lifting, bitmask-accelerated 1-to-2 swap Iterated Local Search (ILS), sound translation and octahedral "
            "<i>B</i><sub>3</sub> canonical-cone symmetry breaking (achieving up to a 48<i>N</i><sup>3</sup> search-space "
            "reduction), and 8-thread Parallel Z3 SAT/PB solving.",
            "We prove exact values <i>α</i>(<i>Q</i><sub>3</sub><sup>3</sup>)=1, <i>α</i>(<i>Q</i><sub>4</sub><sup>3</sup>)=4, "
            "and <i>α</i>(<i>Q</i><sub>5</sub><sup>3</sup>)=7 via UNSAT refutation, and establish verified lower-bound "
            "witnesses in the challenging sub-quadratic regime: <i>α</i>(<i>Q</i><sub>6</sub><sup>3</sup>)≥8, "
            "<i>α</i>(<i>Q</i><sub>7</sub><sup>3</sup>)≥19, <i>α</i>(<i>Q</i><sub>8</sub><sup>3</sup>)≥26, and "
            "<i>α</i>(<i>Q</i><sub>9</sub><sup>3</sup>)≥27. Theoretically, we prove that whenever gcd(<i>N</i>, 210)=1, "
            "the 2D modular lattice <i>S</i><sub>2,5</sub>(<i>N</i>) attains the pigeonhole ceiling "
            "<i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>)=<i>N</i><sup>2</sup>, explaining why <i>N</i>∈{3,…,10} "
            "forms a structurally rich sub-quadratic transition regime. Every discovered witness is automatically "
            "compiled into a self-contained <b>Lean 4 (v4.37.0)</b> formal proof certificate; all <b>20 certificates</b> "
            "pass pure kernel reduction (<font name='MonoR'>by decide</font>, zero <font name='MonoR'>sorry</font>, "
            "zero external axioms) with <b>exit_code = 0</b>.",
            "<b>Keywords:</b> 3D Toroidal Queen Graph, Independence Number, Modular Lattices, Symmetry Breaking, "
            "Parallel Z3 SAT Solver, Lean 4 Formal Verification."
        ],
        styles, bg="#F8FAFC", border=NAVY
    ))
    story.append(Spacer(1, 0.35 * cm))

    # Section 1
    story.append(Paragraph("1. Introduction and Geometric Intuition", styles["h1"]))
    story.append(Paragraph(
        "Determining the maximum number of mutually non-attacking queens on generalized chessboards is a benchmark "
        "problem at the intersection of extremal combinatorics, constraint satisfaction, and automated reasoning. "
        "Unlike a standard bounded board where diagonals terminate at the boundary, a <b>discrete torus</b> wraps "
        "opposite faces seamlessly together via modular arithmetic. Extending this topology to three dimensions yields "
        "the <i>N</i>×<i>N</i>×<i>N</i> toroidal grid (<b>Z</b>/<i>N</i><b>Z</b>)<sup>3</sup>.",
        styles["body"],
    ))
    story.append(make_callout(
        "INTUITIVE INTERPRETATION: What Is a 3D Toroidal Board?",
        [
            "Imagine a 3D video game space where exiting the right face instantly teleports a queen back through the "
            "left face at the same height, and exiting the ceiling re-enters through the floor. Mathematically, this "
            "wrap-around behavior is governed by <b>modular arithmetic (mod N)</b>. Because there are no corners or "
            "boundary walls, every single cell among the <i>N</i><sup>3</sup> positions is geometrically identical "
            "(vertex-transitive symmetry)."
        ],
        styles, bg=CALLOUT_BG, border=TEAL
    ))
    story.append(Spacer(1, 0.25 * cm))
    story.append(Paragraph(
        "This study addresses two gaps: (i) providing rigorously verified, reproducible lower bounds and exact values "
        "across <i>N</i> = 3…9 where exhaustive search explodes combinatorially, and (ii) eliminating software-bug "
        "uncertainty in computer-assisted combinatorics by emitting an independently kernel-checked <b>Lean 4</b> "
        "proof certificate for every discovered configuration.",
        styles["body"],
    ))

    # Section 2
    story.append(Paragraph("2. Graph Formulation and the 13 Queen Attack Lines", styles["h1"]))
    story.append(Paragraph(
        "For an integer <i>N</i> ≥ 3, the <b>3D Toroidal Queen Graph</b> <i>Q</i><sub><i>N</i></sub><sup>3</sup> = (<i>V</i>, <i>E</i>) "
        "has vertex set:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq1_vertex"], "1", 11.5, styles))
    story.append(Paragraph(
        "A 3D queen moves along any non-zero step vector <i>v</i> ∈ {−1, 0, 1}<sup>3</sup> \\ {(0,0,0)}. Since "
        "<i>v</i> and −<i>v</i> generate the same cyclic line on the torus, the 26 unit directions pair into exactly "
        "<b>13 queen attack lines</b> through each vertex. Two distinct vertices <i>a</i> = (<i>x</i><sub>1</sub>, "
        "<i>y</i><sub>1</sub>, <i>z</i><sub>1</sub>) and <i>b</i> = (<i>x</i><sub>2</sub>, <i>y</i><sub>2</sub>, "
        "<i>z</i><sub>2</sub>) are adjacent if and only if:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq2_edge"], "2", 14.5, styles))
    story.append(Paragraph(
        "Defining the modular difference vector (Δ<i>x</i>, Δ<i>y</i>, Δ<i>z</i>) as:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq3_diff"], "3", 13.8, styles))
    story.append(Paragraph(
        "Adjacency holds if and only if (Δ<i>x</i>, Δ<i>y</i>, Δ<i>z</i>) satisfies one of three geometric families:",
        styles["body"],
    ))
    story.append(Paragraph(
        "• <b>3 Axis Lines (Rook):</b> Two coordinates agree — "
        "(Δ<i>y</i> = 0 ∧ Δ<i>z</i> = 0) ∨ (Δ<i>x</i> = 0 ∧ Δ<i>z</i> = 0) ∨ (Δ<i>x</i> = 0 ∧ Δ<i>y</i> = 0).",
        styles["bullet"],
    ))
    story.append(Paragraph(
        "• <b>6 Face Diagonals (Bishop):</b> One coordinate agrees, while the other two differences are either equal "
        "or sum to 0 mod <i>N</i> (e.g., Δ<i>z</i> = 0 and Δ<i>x</i> = Δ<i>y</i> or (Δ<i>x</i>+Δ<i>y</i>) mod <i>N</i> = 0).",
        styles["bullet"],
    ))
    story.append(Paragraph(
        "• <b>4 Space Diagonals:</b> All three differences share the same modular magnitude — "
        "Δ<i>x</i> = Δ<i>y</i> = Δ<i>z</i>, or two equal differences paired with the additive inverse mod <i>N</i>.",
        styles["bullet"],
    ))
    story.append(Spacer(1, 0.15 * cm))
    story.append(make_figure_block(
        figs["fig1"],
        "<b>Figure 1.</b> (a) Toroidal wrap-around intuition on a 5×5 slice showing how diagonals continue seamlessly "
        "modulo 5. (b) The 13 queen attack lines passing through the origin in 3D: 3 axis lines (blue), 6 face "
        "diagonals (dashed teal), and 4 space diagonals (crimson).",
        15.8, styles
    ))
    story.append(Paragraph(
        "The central quantity of interest is the <b>independence number</b> <i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>):",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq4_alpha"], "4", 13.5, styles))

    # Section 3
    story.append(Paragraph("3. Theoretical Upper Bound and Modular Lattice Theorem", styles["h1"]))
    story.append(Paragraph(
        "<b>Proposition 1 (Pigeonhole Ceiling).</b> For every integer <i>N</i> ≥ 1, the independence number satisfies:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq5_upper_en"], "5", 11.2, styles))
    story.append(Paragraph(
        "<i>Proof:</i> The vertex set <i>V</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) partitions into <i>N</i><sup>2</sup> "
        "disjoint vertical <i>z</i>-axis lines <i>L</i><sub><i>x</i>,<i>y</i></sub> = {(<i>x</i>, <i>y</i>, <i>z</i>) : "
        "0 ≤ <i>z</i> < <i>N</i>}. Each line forms a clique of size <i>N</i> in <i>Q</i><sub><i>N</i></sub><sup>3</sup> "
        "and thus contains at most one queen in any independent set. Hence <i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) ≤ <i>N</i><sup>2</sup>. □",
        styles["body"],
    ))
    story.append(make_callout(
        "THEOREM 1 (Exact Quadratic Regime via Modular Affine Lattices)",
        [
            "For integers <i>a</i>, <i>b</i> ∈ <b>Z</b>/<i>N</i><b>Z</b>, define the 2D modular affine lattice "
            "<i>S</i><sub><i>a</i>,<i>b</i></sub>(<i>N</i>) = {(<i>x</i>, <i>y</i>, (<i>ax</i> + <i>by</i>) mod <i>N</i>) : "
            "<i>x</i>, <i>y</i> ∈ <b>Z</b>/<i>N</i><b>Z</b>}. Then <i>S</i><sub><i>a</i>,<i>b</i></sub>(<i>N</i>) is "
            "an independent set of size <i>N</i><sup>2</sup> in <i>Q</i><sub><i>N</i></sub><sup>3</sup> if and only if "
            "gcd(<i>a v</i><sub><i>x</i></sub> + <i>b v</i><sub><i>y</i></sub> − <i>v</i><sub><i>z</i></sub>, <i>N</i>) = 1 "
            "for all <i>v</i> ∈ {−1, 0, 1}<sup>3</sup> with (<i>v</i><sub><i>x</i></sub>, <i>v</i><sub><i>y</i></sub>) ≠ (0, 0). "
            "Setting (<i>a</i>, <i>b</i>) = (2, 5), these 12 linear forms evaluate to {1, 2, 3, 4, 5, 6, 7, 8, −2, −3, −4}, "
            "whose prime divisors lie exclusively in {2, 3, 5, 7}. Consequently, whenever <b>gcd(<i>N</i>, 210) = 1</b> "
            "(e.g., <i>N</i> = 11, 13, 17, 19, …), <b><i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) = <i>N</i><sup>2</sup></b>!"
        ],
        styles, bg=THEOREM_BG, border=NAVY
    ))
    story.append(Spacer(1, 0.15 * cm))
    story.append(make_eq_box(eqs["eq9_lattice"], "6", 13.8, styles))
    story.append(make_eq_box(eqs["eq10_cond"], "7", 14.2, styles))
    story.append(make_eq_box(eqs["eq11_exact"], "8", 13.5, styles))
    story.append(make_callout(
        "WHY ARE N = 7, 8, 9 THE HARDEST SUB-QUADRATIC REGIME?",
        [
            "Because 210 = 2 × 3 × 5 × 7, every dimension <i>N</i> ∈ {3, 4, 5, 6, 7, 8, 9, 10} shares a prime factor "
            "with 210. Thus no single 2D affine lattice can achieve <i>N</i><sup>2</sup> queens, transforming these "
            "dimensions into a non-trivial, high-complexity combinatorial packing regime where hybrid SAT and local "
            "search methods are essential."
        ],
        styles, bg="#FFFBEB", border=AMBER
    ))

    # Section 4
    story.append(Paragraph("4. Hybrid Discovery Architecture and Symmetry Breaking", styles["h1"]))
    story.append(Paragraph(
        "Direct enumeration on <i>Q</i><sub>9</sub><sup>3</sup> (729 vertices, 2<sup>729</sup> ≈ 10<sup>219</sup> subsets) "
        "is computationally intractable. Our <b>discovery_56h.py</b> engine resolves this through a five-stage pipeline "
        "(Figure 2).",
        styles["body"],
    ))
    story.append(make_figure_block(
        figs["fig6"],
        "<b>Figure 2.</b> End-to-end automated discovery, independent verification, Lean 4 formal certification, and "
        "Zenodo archival architecture (discovery_56h.py).",
        16.2, styles
    ))

    story.append(Paragraph("4.1. Sound Translation and Octahedral B₃ Canonical-Cone Symmetry Breaking", styles["h2"]))
    story.append(Paragraph(
        "The automorphism group of <i>Q</i><sub><i>N</i></sub><sup>3</sup> contains the semidirect product of the "
        "<i>N</i><sup>3</sup> toroidal translations and the 48-element signed-permutation (octahedral) group "
        "<i>B</i><sub>3</sub> (3! coordinate permutations × 2<sup>3</sup> sign inversions):",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq6_aut"], "9", 11.2, styles))
    story.append(Paragraph(
        "Without sacrificing completeness (zero risk of false UNSAT), we break this symmetry in two steps: "
        "(1) fix the first queen at the origin (0, 0, 0), immediately eliminating its entire attack shadow "
        "(79 of 343 cells, or 23.0%, on <i>Q</i><sub>7</sub><sup>3</sup>); and (2) for <i>k</i> ≥ 2, enforce that "
        "the lexicographically smallest <i>B</i><sub>3</sub>-orbit representative among all remaining queens lies "
        "inside the <b>canonical octahedral cone</b>:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq7_cone"], "10", 14.2, styles))
    story.append(Paragraph(
        "This prunes up to <b>16,464×</b> symmetric branches for <i>N</i> = 7 and <b>24,576×</b> for <i>N</i> = 8 "
        "(Figure 3). Remaining active cells are encoded via binary conflict clauses and native cardinality constraints "
        "for 8-thread Parallel Z3:",
        styles["body"],
    ))
    story.append(make_eq_box(eqs["eq8_sat"], "11", 14.5, styles))
    story.append(make_figure_block(
        figs["fig2"],
        "<b>Figure 3.</b> (a) Symmetry-breaking reduction on Q_7³: 79 cells eliminated by fixing (0,0,0), 264 active "
        "candidates remaining, and exactly 10 canonical B₃ orbits for the second queen. (b) The 10 canonical cone "
        "representatives C₇ inside 0 ≤ x₂ ≤ y₂ ≤ z₂ ≤ 3.",
        15.8, styles
    ))

    story.append(Paragraph("4.2. Modular Warm-Start and 1-to-2 Swap Iterated Local Search", styles["h2"]))
    story.append(Paragraph(
        "Before invoking Parallel Z3, each dimension executes a rapid modular pre-search scanning 1D linear curves "
        "(<i>x</i>, <i>ax</i> mod <i>N</i>, <i>bx</i> mod <i>N</i>), 2D affine planes (<i>x</i>, <i>y</i>, "
        "(<i>ax</i>+<i>by</i>) mod <i>N</i>), hyperplane cosets, and lifted patterns from <i>N</i>−1. Top seeds are "
        "refined via minimum-blocking greedy extension and bitmask-accelerated <b>1-to-2 swap Iterated Local Search</b> "
        "(removing 1 queen and inserting 2 mutually non-attacking queens), allowing Z3 to begin directly at "
        "<i>k</i><sub>best</sub> + 1.",
        styles["body"],
    ))

    # Section 5
    story.append(Paragraph("5. Experimental Results and Structural Analysis (N = 3 … 9)", styles["h1"]))
    story.append(Paragraph(
        "Table 1 summarizes all exact values and verified lower bounds obtained with 8-thread Parallel Z3 (v5.5.0) and "
        "our hybrid warm-start engine. Every witness passed both a zero-dependency pure-Python verifier and pure "
        "Lean 4 (v4.37.0) kernel compilation (<b>exit_code = 0</b>).",
        styles["body"],
    ))

    table_en = [
        ["Dim (N)", "Cells (N³)", "Discovered α(Q_N³)", "Proof Status", "Density (k/N²)", "Source & Runtime", "Lean 4 (v4.37.0)"],
        ["3", "27", "<b>1</b>", "Exact (UNSAT)", "11.1%", "Origin + Z3 UNSAT (0.00s)", "exit=0 (Verify_N3_k1)"],
        ["4", "64", "<b>4</b>", "Exact (UNSAT)", "25.0%", "Mod2D + Z3 UNSAT (0.44s)", "exit=0 (Verify_N4_k4)"],
        ["5", "125", "<b>7</b>", "Exact (UNSAT)", "28.0%", "Mod1D + Z3 UNSAT (0.30s)", "exit=0 (Verify_N5_k7)"],
        ["6", "216", "<b>8+</b>", "Lower Bound", "22.2%", "N=5→6 Lifting (0.08s)", "exit=0 (Verify_N6_k8)"],
        ["7", "343", "<b>19+</b>", "Lower Bound", "38.8%", "Parallel Z3 (1743.08s)", "exit=0 (Verify_N7_k19)"],
        ["8", "512", "<b>26+</b>", "Lower Bound", "40.6%", "Modular + ILS (0.64s)", "exit=0 (Verify_N8_k26)"],
        ["9", "729", "<b>27+</b>", "Lower Bound", "33.3%", "N=8→9 Lifting (0.11s)", "exit=0 (Verify_N9_k27)"],
    ]
    story.append(make_styled_table(table_en, [1.4, 1.5, 2.2, 2.1, 1.9, 3.8, 3.7], styles))
    story.append(Paragraph(
        "<b>Table 1.</b> Verified exact independence numbers and lower bounds on Q_N³ for N = 3…9. All 20 intermediate "
        "and final Lean 4 certificates compiled with <font name='MonoR'>TOTAL=20, FAILED=0</font>.",
        styles["caption"],
    ))

    story.append(make_figure_block(
        figs["fig3"],
        "<b>Figure 4.</b> 3D scatter visualizations of verified record placements: (left) N = 5, k = 7 (exact), "
        "(center) N = 7, k = 19 (Parallel Z3), and (right) N = 8, k = 26 (Modular + ILS). Marker colors encode "
        "z-layer height with vertical drop-lines to the base plane.",
        16.2, styles
    ))
    story.append(make_figure_block(
        figs["fig4"],
        "<b>Figure 5.</b> Complete layer-by-layer (z-slice) board maps for N = 7 (k = 19, top row) and N = 8 "
        "(k = 26, bottom row), allowing direct visual inspection of queen distribution across all horizontal slices.",
        16.4, styles
    ))
    story.append(make_figure_block(
        figs["fig5"],
        "<b>Figure 6.</b> (a) Discovered α(Q_N³) bounds for N = 3…9 alongside the pigeonhole ceiling N² and the exact "
        "Theorem 1 point α(Q_11³) = 121. (b) Packing density k/N² (%) and warm Lean 4 kernel proof times (1.49s–1.90s).",
        15.8, styles
    ))

    story.append(Paragraph(
        "<b>Structural Insights:</b> Figure 6(b) reveals a striking divisibility-by-3 dip: dimensions divisible by 3 "
        "(<i>N</i> = 6 at 22.2%, <i>N</i> = 9 at 33.3%) exhibit noticeably lower packing density than adjacent "
        "dimensions (<i>N</i> = 5: 28.0%, <i>N</i> = 7: 38.8%, <i>N</i> = 8: 40.6%), caused by short 3-cycle modular "
        "collisions collapsing non-zero residues into {+1, −1} mod 3. Meanwhile, on <i>N</i> = 7, hybrid warm-start "
        "reached <i>k</i> = 17 in 0.16s, after which Parallel Z3 climbed to <i>k</i> = 18 (33.4 min) and "
        "<b><i>k</i> = 19 (29.1 min)</b>, demonstrating the synergy between modular heuristics and exact SAT solving.",
        styles["body"],
    ))

    # Section 6
    story.append(Paragraph("6. Formal Verification in Lean 4 and Reproducibility", styles["h1"]))
    story.append(Paragraph(
        "To guarantee mathematical certainty independent of solver internals, every SAT witness automatically emits a "
        "zero-dependency Lean 4 file (<font name='MonoR'>Verify_N{N}_k{k}.lean</font>) requiring no Mathlib imports. "
        "All 20 generated certificates were compiled using <b>Lean v4.37.0</b> via pure kernel reduction "
        "(<font name='MonoR'>by decide</font>), containing zero <font name='MonoR'>sorry</font>, zero "
        "<font name='MonoR'>axiom</font>, and zero <font name='MonoR'>native_decide</font> statements "
        "(<b>TOTAL = 20, FAILED = 0</b>; largest certificate verified in 1.90s):",
        styles["body"],
    ))

    code_box = Table([[Paragraph(
        "structure Coord3D where x : Nat; y : Nat; z : Nat deriving DecidableEq, BEq, Repr<br/>"
        "def modDiff (n a b : Nat) : Nat := (b + n - a) % n<br/>"
        "def isValidPlacement (n : Nat) (coords : List Coord3D) : Bool :=<br/>"
        "&nbsp;&nbsp;coords.all (inBounds n) &amp;&amp; checkPairs n coords<br/>"
        "theorem record_N8_k26_count : coords.length = 26 := by decide<br/>"
        "theorem record_N8_k26_valid : isValidPlacement 8 coords = true := by decide",
        styles["code"]
    )]], colWidths=[16.6 * cm])
    code_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(code_box)
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        "All source code, witness JSON datasets, and Lean 4 certificates are openly archived under the MIT License on "
        "GitHub (https://github.com/EthYusuf/toroidal-3d-queens-lean) and permanently indexed on Zenodo "
        "(<b>https://doi.org/10.5281/zenodo.25243998</b>).",
        styles["body"],
    ))

    # Section 7
    story.append(Paragraph("7. Conclusion and Future Work", styles["h1"]))
    story.append(Paragraph(
        "We have presented a unified theoretical and formally verified computational study of the 3D Toroidal Queen "
        "Graph <i>Q</i><sub><i>N</i></sub><sup>3</sup>. By proving the modular lattice criterion "
        "gcd(<i>N</i>, 210) = 1 ⇒ <i>α</i>(<i>Q</i><sub><i>N</i></sub><sup>3</sup>) = <i>N</i><sup>2</sup>, we "
        "isolated <i>N</i> ∈ {3,…,10} as the critical sub-quadratic transition window and established kernel-verified "
        "exact values (1, 4, 7) alongside strong lower bounds (8+, 19+, 26+, 27+) for <i>N</i> = 3…9. Future work "
        "will target cube-and-conquer parallel SAT partitioning with lexicographic slice symmetry breaking to close "
        "the exact UNSAT gaps for <i>N</i> = 6 and <i>N</i> = 7, and extend modular-hybrid discovery to <i>N</i> = 8, 9, 10.",
        styles["body"],
    ))

    # References
    story.append(Paragraph("References", styles["h1"]))
    refs_en = [
        "[1] Adın, M. Y. (2026). <i>Formal Discovery of Lower Bounds for Toroidal 3D Queen Graphs via Hybrid Search and Lean 4 Verification</i> (v1.0.0) [Software & Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25243998",
        "[2] Bell, J., & Stevens, B. (2009). A survey of known results and research areas for <i>n</i>-queens. <i>Discrete Mathematics</i>, 309(1), 1–31.",
        "[3] Klarner, D. A. (1967). The problem of reflecting queens. <i>The American Mathematical Monthly</i>, 74(8), 953–955.",
        "[4] de Moura, L., & Bjørner, N. (2008). Z3: An Efficient SMT Solver. <i>Tools and Algorithms for the Construction and Analysis of Systems (TACAS)</i>, LNCS 4963, 337–340.",
        "[5] de Moura, L., & Ullrich, S. (2021). The Lean 4 Theorem Prover and Programming Language. <i>Automated Deduction – CADE 28</i>, LNCS 12699, 625–635.",
        "[6] OEIS Foundation Inc. (2026). <i>The On-Line Encyclopedia of Integer Sequences</i>. https://oeis.org",
    ]
    for r in refs_en:
        story.append(Paragraph(r, styles["ref"]))

    doc.build(
        story,
        onFirstPage=make_header_footer("Toroidal 3D Queen Graphs & Lean 4 Verification", "Page"),
        onLaterPages=make_header_footer("Toroidal 3D Queen Graphs & Lean 4 Verification", "Page"),
    )
    return out_pdf


def main() -> None:
    register_fonts()
    print("Rendering Computer Modern display equations...")
    eqs = build_all_equations()

    print("Generating Turkish figures (300 DPI)...")
    figs_tr = {
        "fig1": make_fig1("tr", FIG_TR),
        "fig2": make_fig2("tr", FIG_TR),
        "fig3": make_fig3("tr", FIG_TR),
        "fig4": make_fig4("tr", FIG_TR),
        "fig5": make_fig5("tr", FIG_TR),
        "fig6": make_fig6("tr", FIG_TR),
    }

    print("Generating English figures (300 DPI)...")
    figs_en = {
        "fig1": make_fig1("en", FIG_EN),
        "fig2": make_fig2("en", FIG_EN),
        "fig3": make_fig3("en", FIG_EN),
        "fig4": make_fig4("en", FIG_EN),
        "fig5": make_fig5("en", FIG_EN),
        "fig6": make_fig6("en", FIG_EN),
    }

    print("Building Turkish journal PDF...")
    pdf_tr = build_turkish_pdf(eqs, figs_tr)
    print(f"Created: {pdf_tr} ({pdf_tr.stat().st_size:,} bytes)")

    print("Building English journal PDF...")
    pdf_en = build_english_pdf(eqs, figs_en)
    print(f"Created: {pdf_en} ({pdf_en.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
