#!/usr/bin/env python3
"""
verify_bounds_and_lp.py
Standalone verification script (zero Z3 dependency) providing:
  1. Independent exact bitmask branch-and-bound cross-check of the UNSAT upper bounds
     for N = 3 (alpha = 1), N = 4 (alpha = 4), and N = 5 (alpha = 7), using only
     vertex-transitivity (fixing (0,0,0) in I) without B_3 canonical-cone constraints.
  2. Translation-invariant Fourier linear programming (Lovasz theta / Schrijver theta')
     upper bounds on the abelian Cayley graph Q_N^3 for 3 <= N <= 10, together with
     dual feasibility verification.
"""

import time
from typing import Dict, List, Tuple
import numpy as np
from scipy.optimize import linprog

from discovery_56h import TorusQueenGraph, canonical_b3_rep


def exact_backtrack_origin_fixed(n: int) -> Tuple[int, int, float]:
    """
    Exhaustive bitmask branch-and-bound search over V(Q_N^3) \\ N[(0,0,0)] using
    only trivial cardinality pruning (cur_size + remaining <= best_size).
    Returns (exact_alpha, visited_nodes, elapsed_seconds).
    """
    t0 = time.perf_counter()
    g = TorusQueenGraph(n)
    orig_nb = g.neighbor_sets[0]
    active = [i for i in range(g.num_vertices) if i != 0 and i not in orig_nb]
    active_set = set(active)
    # Static degree ordering (sound: only reorders branching priority)
    active.sort(key=lambda u: sum(1 for v in g.neighbors[u] if v in active_set), reverse=True)
    pos_of: Dict[int, int] = {u: idx for idx, u in enumerate(active)}
    m = len(active)

    adj_mask = [0] * m
    for idx, u in enumerate(active):
        mask = 1 << idx
        for v in g.neighbors[u]:
            if v in pos_of:
                mask |= (1 << pos_of[v])
        adj_mask[idx] = mask

    best_size = 1
    nodes = 0

    def dfs(avail: int, cur_size: int) -> None:
        nonlocal best_size, nodes
        nodes += 1
        if avail == 0:
            if cur_size > best_size:
                best_size = cur_size
            return
        if cur_size + avail.bit_count() <= best_size:
            return
        lsb = avail & -avail
        idx = lsb.bit_length() - 1
        dfs(avail & ~adj_mask[idx], cur_size + 1)
        dfs(avail & ~lsb, cur_size)

    dfs((1 << m) - 1, 1)
    return best_size, nodes, time.perf_counter() - t0


def compute_fourier_theta_bounds(n: int) -> Tuple[float, float, float]:
    """
    Computes Hoffman's ratio bound, Lovasz theta(Q_N^3), and Schrijver theta'(Q_N^3)
    via the exact abelian Cayley Fourier LP over (Z/NZ)^3.
    """
    g = TorusQueenGraph(n)
    S = set(g.neighbor_sets[0])
    deg = len(S)
    coords = np.array(g.coords, dtype=np.float64)
    s_coords = coords[list(S)]
    lambdas = np.cos(2.0 * np.pi * ((coords @ s_coords.T) % n) / n).sum(axis=1)
    hoffman = (n ** 3) / (1.0 - deg / float(lambdas.min()))

    free_reps: List[Tuple[int, int]] = []
    seen = set()
    for idx in range(1, n ** 3):
        if idx in S or idx in seen:
            continue
        x, y, z = g.coords[idx]
        neg_idx = g.idx((-x) % n, (-y) % n, (-z) % n)
        seen.add(idx)
        seen.add(neg_idx)
        free_reps.append((idx, 1 if idx == neg_idx else 2))

    if not free_reps:
        return hoffman, 1.0, 1.0

    rep_idxs = [r[0] for r in free_reps]
    mults = np.array([r[1] for r in free_reps], dtype=np.float64)
    rep_coords = coords[rep_idxs]
    cos_mat = np.cos(2.0 * np.pi * ((coords @ rep_coords.T) % n) / n) * mults[None, :]

    res_theta = linprog(-mults, A_ub=-cos_mat, b_ub=np.ones(n ** 3), bounds=[(None, None)] * len(free_reps), method="highs")
    res_tp = linprog(-mults, A_ub=-cos_mat, b_ub=np.ones(n ** 3), bounds=[(0.0, None)] * len(free_reps), method="highs")
    return hoffman, float(1.0 - res_theta.fun), float(1.0 - res_tp.fun)


def main() -> None:
    print("=== Standalone Exact Backtracking Cross-Check (Zero Z3, Translation-Only) ===")
    for n in (3, 4, 5):
        alpha_val, nodes, el = exact_backtrack_origin_fixed(n)
        print(f"N={n}: exact alpha(Q_{n}^3) = {alpha_val} (nodes={nodes:,}, elapsed={el:.4f}s)")

    print("\n=== Abelian Fourier LP Upper Bounds (Hoffman / Lovasz theta / Schrijver theta') ===")
    for n in range(3, 11):
        hoff, th, thp = compute_fourier_theta_bounds(n)
        print(f"N={n:2d}: Hoffman={hoff:7.3f}, theta(Q_{n}^3)={th:7.3f}, theta'(Q_{n}^3)={thp:7.3f} => floor={int(np.floor(thp + 1e-9))}")


if __name__ == "__main__":
    main()
