#!/usr/bin/env python3
"""
generate_figures_v2.py
Generates 6 publication-grade 300-DPI academic figures (English) for the complete
sub-quadratic regime N = 3..10:
  - N=3: 1 (exact)
  - N=4: 4 (exact)
  - N=5: 7 (exact)
  - N=6: 8 (exact, Theorem 2)
  - N=7: 19+ (Parallel Z3)
  - N=8: 26+ (Modular + ILS)
  - N=9: 27 (exact, Theorem 2)
  - N=10: 52+ (8-Core Parallel Bitmask ILS)
"""

import json
from pathlib import Path
from typing import List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
FIG_EN = ROOT / "paper" / "figures_en"
FIG_EN.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "mathtext.fontset": "cm",
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

NAVY = "#1B365D"
TEAL = "#0D7377"
CRIMSON = "#B91C1C"
AMBER = "#B45309"
SLATE = "#334155"


def load_coords(n: int, k: int) -> List[Tuple[int, int, int]]:
    p = RESULTS_DIR / f"record_N{n}_k{k}.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    return [tuple(c) for c in data["coords"]]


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


def make_fig1() -> Path:
    fig = plt.figure(figsize=(10.5, 4.5), dpi=300)

    # Panel A: 2D Modular Wrap-Around on (Z/5Z)^2
    ax1 = fig.add_subplot(1, 2, 1)
    n = 5
    for x in range(n):
        for y in range(n):
            fc = "#F8FAFC" if (x + y) % 2 == 0 else "#E2E8F0"
            ax1.add_patch(Rectangle((x, y), 1, 1, facecolor=fc, edgecolor="#94A3B8", lw=0.7))

    diag = [(1, 1), (2, 2), (3, 3), (4, 4), (0, 0)]
    for (x, y) in diag:
        ax1.add_patch(Rectangle((x, y), 1, 1, facecolor="#DBEAFE", edgecolor="#2563EB", lw=1.2, alpha=0.85))
    anti = [(2, 0), (3, 4), (4, 3), (0, 2)]
    for (x, y) in anti:
        ax1.add_patch(Rectangle((x, y), 1, 1, facecolor="#FEE2E2", edgecolor="#DC2626", lw=1.2, alpha=0.85))

    ax1.scatter([1.5], [1.5], s=250, c=NAVY, zorder=5, edgecolors="white", linewidths=1.5)
    ax1.text(1.5, 1.5, "Q", color="white", ha="center", va="center", fontsize=11, fontweight="bold", zorder=6)

    ax1.annotate("", xy=(5.15, 4.95), xytext=(4.55, 4.55), arrowprops=dict(arrowstyle="->", color="#2563EB", lw=2.0))
    ax1.annotate("", xy=(0.45, 0.45), xytext=(-0.15, -0.05), arrowprops=dict(arrowstyle="->", color="#2563EB", lw=2.0))
    ax1.annotate("", xy=(2.5, -0.2), xytext=(2.5, 0.35), arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.8, ls="--"))
    ax1.annotate("", xy=(3.5, 4.65), xytext=(3.5, 5.2), arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.8, ls="--"))

    ax1.set_xlim(-0.35, 5.35)
    ax1.set_ylim(-0.35, 5.35)
    ax1.set_xticks([i + 0.5 for i in range(n)])
    ax1.set_xticklabels([str(i) for i in range(n)], fontsize=9)
    ax1.set_yticks([i + 0.5 for i in range(n)])
    ax1.set_yticklabels([str(i) for i in range(n)], fontsize=9)
    ax1.set_aspect("equal")
    ax1.set_xlabel(r"$x \in \mathbb{Z}/5\mathbb{Z}$", fontsize=10, color=SLATE)
    ax1.set_ylabel(r"$y \in \mathbb{Z}/5\mathbb{Z}$", fontsize=10, color=SLATE)
    ax1.set_title("(a) Toroidal Diagonal Wrap-Around ($N = 5$)", fontsize=10.5, fontweight="bold", color=NAVY, pad=10)

    # Panel B: 13 Queen Attack Lines in 3D
    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    axes_dirs = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    face_dirs = [(1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1)]
    space_dirs = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]

    for i, (dx, dy, dz) in enumerate(axes_dirs):
        ax2.plot([-dx, dx], [-dy, dy], [-dz, dz], color="#2563EB", lw=2.5, label="3 Axis lines" if i == 0 else None)
    for i, (dx, dy, dz) in enumerate(face_dirs):
        ax2.plot([-dx, dx], [-dy, dy], [-dz, dz], color=TEAL, lw=1.7, ls="--", alpha=0.85, label="6 Face diagonals" if i == 0 else None)
    for i, (dx, dy, dz) in enumerate(space_dirs):
        ax2.plot([-dx, dx], [-dy, dy], [-dz, dz], color=CRIMSON, lw=1.8, ls="-.", alpha=0.9, label="4 Space diagonals" if i == 0 else None)

    ax2.scatter([0], [0], [0], s=140, c=NAVY, edgecolors="white", linewidths=1.2, zorder=10)
    ax2.set_xlim(-1.1, 1.1)
    ax2.set_ylim(-1.1, 1.1)
    ax2.set_zlim(-1.1, 1.1)
    ax2.set_xticks([-1, 0, 1])
    ax2.set_yticks([-1, 0, 1])
    ax2.set_zticks([-1, 0, 1])
    ax2.set_xlabel(r"$\Delta x$", fontsize=9, labelpad=2)
    ax2.set_ylabel(r"$\Delta y$", fontsize=9, labelpad=2)
    ax2.set_zlabel(r"$\Delta z$", fontsize=9, labelpad=2)
    ax2.view_init(elev=22, azim=35)
    ax2.legend(loc="upper left", fontsize=8.0, frameon=True, facecolor="white", framealpha=0.92)
    ax2.set_title("(b) 13 Queen Attack Lines in $(\\mathbb{Z}/N\\mathbb{Z})^3$", fontsize=10.5, fontweight="bold", color=NAVY, pad=10)

    plt.tight_layout(pad=1.5)
    out = FIG_EN / "fig1_torus_and_13_directions.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig2() -> Path:
    fig = plt.figure(figsize=(10.5, 4.4), dpi=300)
    n = 7

    ax1 = fig.add_subplot(1, 2, 1)
    blocked = sum(1 for x in range(n) for y in range(n) for z in range(n) if attacks_torus(n, (0, 0, 0), (x, y, z)))
    remaining = n**3 - blocked
    cone = [
        (x, y, z)
        for x in range(n // 2 + 1)
        for y in range(x, n // 2 + 1)
        for z in range(y, n // 2 + 1)
        if not attacks_torus(n, (0, 0, 0), (x, y, z))
    ]
    labels = ["Eliminated\n(Origin Shadow)", "Active\nCandidates", "Canonical $B_3$ Cone\n(2nd-Queen Orbits)"]
    vals = [blocked, remaining, len(cone)]
    bars = ax1.bar(labels, vals, color=[CRIMSON, TEAL, NAVY], width=0.55, edgecolor="#1E293B", lw=0.8)
    for bar, v in zip(bars, vals):
        pct = 100.0 * v / (n**3)
        ax1.text(bar.get_x() + bar.get_width() / 2.0, v + 6, f"{v}\n({pct:.1f}%)",
                 ha="center", va="bottom", fontsize=9, fontweight="bold", color="#0F172A")
    ax1.set_ylim(0, 320)
    ax1.set_ylabel("Vertex Count (Total $N^3 = 343$)", fontsize=9.5, color=SLATE)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.set_title("(a) Vertex Counts on $Q_7^3$ (Group Order $48N^3 = 16{,}464$)", fontsize=9.9, fontweight="bold", color=NAVY, pad=10)
    ax1.tick_params(axis="x", labelsize=8.5)

    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    xs, ys, zs = [p[0] for p in cone], [p[1] for p in cone], [p[2] for p in cone]
    ax2.scatter([0], [0], [0], s=180, c=CRIMSON, marker="*", label="Fixed $(0,0,0)$", zorder=10)
    ax2.scatter(xs, ys, zs, s=95, c=NAVY, edgecolors="white", linewidths=1.0, label=f"Canonical Cone $C_7$ ({len(cone)} orbits)", zorder=8)
    for (x, y, z) in cone:
        ax2.text(x + 0.08, y + 0.08, z + 0.08, f"({x},{y},{z})", fontsize=7.0, color="#1E293B")

    verts = [(0, 0, 0), (0, 0, 3), (0, 3, 3), (3, 3, 3)]
    for i, j in [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]:
        p1, p2 = verts[i], verts[j]
        ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], color="#94A3B8", ls="--", lw=1.0)

    ax2.set_xlim(-0.2, 3.4)
    ax2.set_ylim(-0.2, 3.4)
    ax2.set_zlim(-0.2, 3.4)
    ax2.set_xticks([0, 1, 2, 3])
    ax2.set_yticks([0, 1, 2, 3])
    ax2.set_zticks([0, 1, 2, 3])
    ax2.set_xlabel("$x_2$", fontsize=9.5)
    ax2.set_ylabel("$y_2$", fontsize=9.5)
    ax2.set_zlabel("$z_2$", fontsize=9.5)
    ax2.view_init(elev=20, azim=-48)
    ax2.legend(loc="upper left", fontsize=8.0, frameon=True, facecolor="white")
    ax2.set_title("(b) Octahedral $B_3$ Cone ($0 \\leq x_2 \\leq y_2 \\leq z_2 \\leq 3$)", fontsize=10.2, fontweight="bold", color=NAVY, pad=10)

    plt.tight_layout(pad=1.5)
    out = FIG_EN / "fig2_symmetry_breaking.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig3() -> Path:
    fig = plt.figure(figsize=(11.6, 4.1), dpi=300)
    cases = [
        (7, 19, "$N = 7,\\ k = 19$ (Parallel Z3)"),
        (8, 26, "$N = 8,\\ k = 26$ (Modular + ILS)"),
        (10, 52, "$N = 10,\\ k = 52$ (8-Core Bitmask ILS)"),
    ]
    cmap = plt.cm.viridis

    for idx, (n, k, title) in enumerate(cases, 1):
        coords = load_coords(n, k)
        ax = fig.add_subplot(1, 3, idx, projection="3d")
        xs, ys, zs = [c[0] for c in coords], [c[1] for c in coords], [c[2] for c in coords]
        cols = [cmap(z / max(1, n - 1)) for z in zs]
        for x, y, z in coords:
            ax.plot([x, x], [y, y], [0, z], color="#CBD5E1", lw=0.7, ls=":", zorder=1)
        ax.scatter(xs, ys, zs, s=46 if n <= 8 else 32, c=cols, edgecolors="#0F172A", linewidths=0.6, depthshade=False, zorder=5)
        ax.set_xlim(-0.4, n - 0.6)
        ax.set_ylim(-0.4, n - 0.6)
        ax.set_zlim(-0.4, n - 0.6)
        ticks = range(0, n, 2) if n == 10 else range(n)
        ax.set_xticks(ticks)
        ax.set_yticks(ticks)
        ax.set_zticks(ticks)
        ax.tick_params(labelsize=7.5)
        ax.set_xlabel("$x$", fontsize=8.8, labelpad=1)
        ax.set_ylabel("$y$", fontsize=8.8, labelpad=1)
        ax.set_zlabel("$z$", fontsize=8.8, labelpad=1)
        ax.view_init(elev=22, azim=38)
        ax.set_title(title, fontsize=9.8, fontweight="bold", color=NAVY, pad=6)

    plt.tight_layout(pad=1.2)
    out = FIG_EN / "fig3_3d_witnesses.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig4() -> Path:
    fig, axes = plt.subplots(2, 10, figsize=(12.6, 3.3), dpi=300)

    # Top row: N=7, k=19 (7 slices)
    coords7 = load_coords(7, 19)
    for z in range(10):
        ax = axes[0, z]
        if z >= 7:
            ax.axis("off")
            continue
        n = 7
        for x in range(n):
            for y in range(n):
                fc = "#F8FAFC" if (x + y) % 2 == 0 else "#E2E8F0"
                ax.add_patch(Rectangle((x, y), 1, 1, facecolor=fc, edgecolor="#CBD5E1", lw=0.35))
        sq = [(x, y) for (x, y, zz) in coords7 if zz == z]
        for (x, y) in sq:
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=TEAL, edgecolor=NAVY, lw=0.7))
            ax.text(x + 0.5, y + 0.5, "Q", color="white", ha="center", va="center", fontsize=5.8, fontweight="bold")
        ax.set_xlim(0, n)
        ax.set_ylim(0, n)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect("equal")
        ax.set_title(f"N=7, z={z} ({len(sq)})", fontsize=6.8, fontweight="bold", color=NAVY, pad=2)

    # Bottom row: N=10, k=52 (10 slices)
    coords10 = load_coords(10, 52)
    for z in range(10):
        ax = axes[1, z]
        n = 10
        for x in range(n):
            for y in range(n):
                fc = "#F8FAFC" if (x + y) % 2 == 0 else "#E2E8F0"
                ax.add_patch(Rectangle((x, y), 1, 1, facecolor=fc, edgecolor="#CBD5E1", lw=0.3))
        sq = [(x, y) for (x, y, zz) in coords10 if zz == z]
        for (x, y) in sq:
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=CRIMSON, edgecolor="#7F1D1D", lw=0.6))
            ax.text(x + 0.5, y + 0.5, "Q", color="white", ha="center", va="center", fontsize=4.6, fontweight="bold")
        ax.set_xlim(0, n)
        ax.set_ylim(0, n)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect("equal")
        ax.set_title(f"N=10, z={z} ({len(sq)})", fontsize=6.8, fontweight="bold", color=CRIMSON, pad=2)

    fig.suptitle(
        "Layer-by-Layer ($z$-Slice) Verified Placements: Top Row $N = 7\\ (k = 19)$, Bottom Row $N = 10\\ (k = 52)$",
        fontsize=10.2, fontweight="bold", color=NAVY, y=0.99
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93], pad=0.45)
    out = FIG_EN / "fig4_layer_slices_N7_N10.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig5() -> Path:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4), dpi=300)

    ns = np.array([3, 4, 5, 6, 7, 8, 9, 10])
    ks = np.array([1, 4, 7, 8, 19, 26, 27, 52])
    slice_ub = np.array([3, 8, 25, 24, 49, 48, 63, 90])
    thm2_mask = np.array([True, False, False, True, False, False, True, False])
    z3_mask = np.array([False, True, True, False, False, False, False, False])
    lb_mask = ~(thm2_mask | z3_mask)
    ns_ext = np.array([3, 4, 5, 6, 7, 8, 9, 10, 11])

    # Panel A: Bounds vs N^2, Slice bound N*alpha(Q_N^2), and Theorem 2 (N^3 / 27 for 3 | N)
    ax1.plot(ns_ext, ns_ext**2, "--", color="#64748B", lw=1.5, label="Pigeonhole bound $N^2$")
    ax1.plot(ns, slice_ub, "-.", color="#2563EB", lw=1.4, alpha=0.8, label="Slice bound $N\\alpha(Q_N^2)$ (Prop. 2)")
    div3_n = np.array([3, 6, 9])
    ax1.plot(div3_n, (div3_n // 3)**3, ":", color=AMBER, lw=1.8, label="Theorem 2 bound $(N/3)^3$ ($3 \\mid N$)")
    ax1.plot(ns, ks, "-", color=NAVY, lw=1.8, alpha=0.8)
    ax1.scatter(ns[thm2_mask], ks[thm2_mask], s=85, c=TEAL, edgecolors="white", lw=1.2, zorder=6,
                label="Exact $\\alpha(Q_N^3)$ (Thm. 2 + Lean 4)")
    ax1.scatter(ns[z3_mask], ks[z3_mask], s=85, c="#0284C7", marker="s", edgecolors="white", lw=1.2, zorder=6,
                label="Z3/B&B UNSAT + Lean 4 witness")
    ax1.scatter(ns[lb_mask], ks[lb_mask], s=85, c=CRIMSON, marker="D", edgecolors="white", lw=1.2, zorder=6,
                label="Lower-bound witness (Lean 4)")
    ax1.scatter([11], [121], s=110, c=AMBER, marker="*", edgecolors="#0F172A", lw=0.8, zorder=7,
                label="Known construction ($N=11,\\ \\alpha=121$)")

    for n_val, k_val, t2, z3u in zip(ns, ks, thm2_mask, z3_mask):
        lbl = f"{k_val}" if t2 else (f"{k_val}*" if z3u else f"{k_val}+")
        y_off = 8 if n_val != 9 else -14
        ax1.annotate(lbl, (n_val, k_val), textcoords="offset points", xytext=(0, y_off),
                     ha="center", fontsize=8.2, fontweight="bold", color="#0F172A")

    ax1.set_xlabel("Torus Order $N$", fontsize=9.8, color=SLATE)
    ax1.set_ylabel("Independent Queens $\\alpha(Q_N^3)$", fontsize=9.8, color=SLATE)
    ax1.set_xticks(ns_ext)
    ax1.set_ylim(0, 138)
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="upper left", fontsize=6.9, frameon=True, facecolor="white")
    ax1.set_title("(a) Computed Values and Bounds ($3 \\leq N \\leq 10$)", fontsize=10.0, fontweight="bold", color=NAVY, pad=8)

    # Panel B: Occupancy Ratio k / N^2 (%) + Lean 4 Kernel Verification Time
    density = 100.0 * ks / (ns**2)
    lean_times = np.array([1.46, 1.28, 1.31, 1.34, 1.48, 1.51, 1.72, 24.76])

    bar_colors = [TEAL if (t2 or z3u) else "#2563EB" for t2, z3u in zip(thm2_mask, z3_mask)]
    bars = ax2.bar(ns - 0.16, density, width=0.42, color=bar_colors, alpha=0.88,
                   label="Occupancy ratio $k / N^2$ (%)")
    for b, d_val in zip(bars, density):
        ax2.text(b.get_x() + b.get_width() / 2.0, d_val + 1.4, f"{d_val:.1f}%",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold", color="#1E293B")

    ax2.set_xlabel("Torus Order $N$", fontsize=9.8, color=SLATE)
    ax2.set_ylabel("Occupancy Ratio $k / N^2$ (%)", fontsize=9.4, color=NAVY)
    ax2.set_xticks(ns)
    ax2.set_ylim(0, 68)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    ax2b = ax2.twinx()
    ax2b.plot(ns + 0.16, lean_times, "o-", color=CRIMSON, lw=1.8, markersize=5.5,
              label="Lean 4.37.0 witness check (s, log)")
    ax2b.set_yscale("log")
    ax2b.set_ylabel("Lean 4 Witness Check Time (s, log scale)", fontsize=9.2, color=CRIMSON)
    ax2b.set_ylim(0.5, 60.0)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.5, frameon=True, facecolor="white")
    ax2.set_title("(b) Occupancy Ratio & Lean 4 Witness Runtime", fontsize=10.0, fontweight="bold", color=NAVY, pad=8)

    plt.tight_layout(pad=1.5)
    out = FIG_EN / "fig5_scaling_and_bounds.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig6() -> Path:
    fig, ax = plt.subplots(figsize=(11.4, 2.7), dpi=300)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 2.8)
    ax.axis("off")

    boxes = [
        ("1. Graph Model", "Q_N^3 = (Z/NZ)^3\n13 Queen Directions\nBitmask Adjacency", "#EFF6FF", NAVY),
        ("2. Local Search", "1D/2D Modular Seeds\n8-Core Bitmask ILS\nPlateau + 1-2 Swaps", "#F0FDFA", TEAL),
        ("3. Symmetry & SAT", "|T x B_3| = 48N^3\nCanonical Cone C_N\nZ3 5.5.0 & B&B Check", "#FEF2F2", CRIMSON),
        ("4. Upper Bounds", "Prop 2: N*alpha(Q_N^2)\nThm 2: 3|N => (N/3)^3\nPython Conflict Check", "#FFFBEB", AMBER),
        ("5. Lean 4 & Archive", "22 Standalone .lean\nby decide (exit_code=0)\nZenodo Concept DOI", "#ECFDF5", "#047857"),
    ]
    x_positions = [0.2, 2.6, 5.0, 7.4, 9.8]
    w, h, y0 = 2.15, 1.85, 0.45

    for i, ((title, body, bg, border), x0) in enumerate(zip(boxes, x_positions)):
        rect = FancyBboxPatch(
            (x0, y0), w, h,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            facecolor=bg, edgecolor=border, linewidth=1.6
        )
        ax.add_patch(rect)
        ax.text(x0 + w / 2, y0 + h - 0.34, title, ha="center", va="center",
                fontsize=8.5, fontweight="bold", color=border)
        ax.plot([x0 + 0.15, x0 + w - 0.15], [y0 + h - 0.58, y0 + h - 0.58], color=border, lw=0.8, alpha=0.5)
        ax.text(x0 + w / 2, y0 + 0.62, body, ha="center", va="center",
                fontsize=7.4, color="#1E293B", linespacing=1.45)
        if i < len(boxes) - 1:
            ax.add_patch(FancyArrowPatch(
                (x0 + w + 0.08, y0 + h / 2), (x_positions[i + 1] - 0.08, y0 + h / 2),
                arrowstyle="-|>,head_length=6,head_width=3.5", color="#475569", lw=1.6
            ))

    ax.text(
        6.1, 2.55,
        "Computational Search, Algebraic Upper Bounds, and Lean 4 Witness Verification Pipeline",
        ha="center", va="center", fontsize=9.8, fontweight="bold", color=NAVY
    )
    out = FIG_EN / "fig6_pipeline_architecture.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def main() -> None:
    for fn in (make_fig1, make_fig2, make_fig3, make_fig4, make_fig5, make_fig6):
        p = fn()
        print(f"Generated {p.name}")


if __name__ == "__main__":
    main()
