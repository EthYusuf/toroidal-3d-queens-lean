#!/usr/bin/env python3
"""
tighten_bounds.py
Task 1 & Task 2 Execution Engine:
  1. N = 6: Fast parallel ILS + Sound B_3-Cone Cube-and-Conquer Parallel Z3 to lock EXACT UNSAT.
  2. N = 9: 8-core Parallel Bitmask Modular + Plateau/1-2-Swap ILS + Z3 pass (target k >= 31-34+).
  3. N = 10: 8-core Parallel Bitmask Modular + Plateau/1-2-Swap ILS + Z3 pass (target k >= 36-42+).
Every new record is verified by the standalone pure-Python verifier and atomically
saved as both JSON (results/record_N{N}_k{k}.json) and Lean 4 (results/Verify_N{N}_k{k}.lean).
"""

import json
import os
import random
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from z3 import AtLeast, AtMost, Bool, Not, Or, Solver, is_true, sat, set_param, unsat

from discovery_56h import (
    DIRECTIONS_13,
    RESULTS_DIR,
    Coord,
    TorusQueenGraph,
    atomic_write_text,
    canonical_b3_rep,
    load_existing_best_record,
    log,
    modular_presearch_seeds,
    save_verified_record,
    verify_independent_queens,
)

NUM_CORES = max(1, os.cpu_count() or 1)


# =============================================================================
# HIGH-SPEED BITMASK PLATEAU + 1-TO-2 SWAP ITERATED LOCAL SEARCH (ILS)
# =============================================================================
def _bitmask_ils_worker(args: Tuple[int, float, int, List[List[int]], List[int]]) -> Tuple[int, List[Coord], int]:
    """
    Runs bitmask-accelerated greedy + 1-to-2 swap + plateau walk + ruin-and-recreate ILS
    in an independent worker process.
    """
    n, time_budget, seed_id, initial_seeds, start_best = args
    t0 = time.monotonic()
    rng = random.Random(seed_id)
    graph = TorusQueenGraph(n)
    n_v = graph.num_vertices
    nb_list = graph.neighbors
    nb_sets = graph.neighbor_sets
    atk_masks = graph.attack_masks
    all_mask = (1 << n_v) - 1

    def greedy_fill(seed_idxs: Sequence[int]) -> List[int]:
        sel: List[int] = []
        blocked = 0
        for v in seed_idxs:
            if not ((blocked >> v) & 1):
                sel.append(v)
                blocked |= atk_masks[v]
        free = all_mask & ~blocked
        while free:
            # Sample up to 48 free vertices (or all if fewer) for fast min-degree choice
            cands: List[int] = []
            m = free
            while m:
                lsb = m & -m
                cands.append(lsb.bit_length() - 1)
                m ^= lsb
            if len(cands) > 48:
                cands = rng.sample(cands, 48)
            best_deg = 10**9
            best_c: List[int] = []
            for v in cands:
                deg = (atk_masks[v] & free).bit_count()
                if deg < best_deg:
                    best_deg = deg
                    best_c = [v]
                elif deg == best_deg:
                    best_c.append(v)
            chosen = rng.choice(best_c)
            sel.append(chosen)
            blocked |= atk_masks[chosen]
            free = all_mask & ~blocked
        return sel

    def build_state(sel: List[int]) -> Tuple[List[int], List[int]]:
        ac = [0] * n_v
        for v in sel:
            ac[v] += 1
            for u in nb_list[v]:
                ac[u] += 1
        return list(sel), ac

    def add_q(cur: List[int], ac: List[int], v: int) -> None:
        cur.append(v)
        ac[v] += 1
        for u in nb_list[v]:
            ac[u] += 1

    def rem_q_at(cur: List[int], ac: List[int], pos: int) -> int:
        v = cur.pop(pos)
        ac[v] -= 1
        for u in nb_list[v]:
            ac[u] -= 1
        return v

    best_sel = list(start_best) if start_best else greedy_fill([0])
    # Evaluate provided modular seeds first
    for sd in initial_seeds:
        if time.monotonic() - t0 > time_budget * 0.25:
            break
        cand = greedy_fill(sd)
        if len(cand) > len(best_sel):
            best_sel = cand

    cur, ac = build_state(best_sel)
    tabu: Dict[int, int] = {}
    step = 0
    stagnant = 0

    while time.monotonic() - t0 < time_budget:
        step += 1

        # 1. Greedily add any free vertex immediately
        free_verts = [v for v in range(n_v) if ac[v] == 0]
        if free_verts:
            v = rng.choice(free_verts)
            add_q(cur, ac, v)
            if len(cur) > len(best_sel):
                best_sel = list(cur)
                stagnant = 0
            continue

        # 2. Scan for a 1-to-2 improvement or collect plateau 1-to-1 moves
        order = list(range(len(cur)))
        rng.shuffle(order)
        improved = False
        plateau_moves: List[Tuple[int, int]] = []

        for pos in order:
            q = cur[pos]
            # Temporarily decrement
            ac[q] -= 1
            for u in nb_list[q]:
                ac[u] -= 1

            cands = [u for u in nb_list[q] if ac[u] == 0]
            c_len = len(cands)
            if c_len >= 2:
                # Check if any pair in cands is non-attacking -> 1-to-2 improvement!
                found = None
                for i in range(c_len):
                    u1 = cands[i]
                    nb1 = nb_sets[u1]
                    for j in range(i + 1, c_len):
                        u2 = cands[j]
                        if u2 not in nb1:
                            found = (u1, u2)
                            break
                    if found is not None:
                        break
                if found is not None:
                    cur.pop(pos)
                    add_q(cur, ac, found[0])
                    add_q(cur, ac, found[1])
                    improved = True
                    stagnant = 0
                    if len(cur) > len(best_sel):
                        best_sel = list(cur)
                    break

            if c_len >= 1:
                for u in cands:
                    if tabu.get(u, 0) < step:
                        plateau_moves.append((pos, u))

            # Revert q
            ac[q] += 1
            for u in nb_list[q]:
                ac[u] += 1

        if improved:
            continue

        stagnant += 1

        # 3. Plateau 1-to-1 move or Ruin-and-Recreate perturbation
        if plateau_moves and stagnant < 120:
            pos, u = rng.choice(plateau_moves)
            old_q = rem_q_at(cur, ac, pos)
            tabu[old_q] = step + rng.randint(6, 16)
            add_q(cur, ac, u)
        else:
            # Ruin-and-recreate from best_sel (or fresh start occasionally)
            if rng.random() < 0.90:
                base = list(best_sel)
                drop = rng.randint(2, max(3, min(8, len(base) // 3)))
                for _ in range(min(drop, len(base) - 1)):
                    base.pop(rng.randrange(len(base)))
                cur = greedy_fill(base)
            else:
                cur = greedy_fill([rng.randrange(n_v)])
            cur, ac = build_state(cur)
            if len(cur) > len(best_sel):
                best_sel = list(cur)
            stagnant = 0

    best_coords = sorted(graph.coords[i] for i in best_sel)
    return len(best_coords), best_coords, step


def run_parallel_ils(
    n: int,
    wall_seconds: float,
    prev_coords: Optional[List[Coord]] = None,
    rounds: int = 3,
) -> Tuple[int, List[Coord]]:
    graph = TorusQueenGraph(n)
    best_k, best_coords = load_existing_best_record(n)
    raw_seeds = modular_presearch_seeds(graph, prev_n_coords=prev_coords)
    seed_lists = [s for _, s in raw_seeds]
    per_round = wall_seconds / max(1, rounds)

    log(f"[P-ILS] N={n}: Starting {NUM_CORES}-core Parallel Bitmask ILS "
        f"(current best_k={best_k}, {rounds} rounds x {per_round:.1f}s)...")

    t_all = time.monotonic()
    for r in range(rounds):
        start_best_idxs = [graph.idx(*c) for c in best_coords] if best_coords else []
        tasks = []
        for w in range(NUM_CORES):
            # Distribute modular seeds across workers
            w_seeds = seed_lists[w::NUM_CORES] if r == 0 else []
            tasks.append((n, per_round, 100000 * n + 1000 * r + w, w_seeds, start_best_idxs))

        total_steps = 0
        with ProcessPoolExecutor(max_workers=NUM_CORES) as ex:
            futs = [ex.submit(_bitmask_ils_worker, t) for t in tasks]
            for fut in as_completed(futs):
                k_found, coords_found, steps = fut.result()
                total_steps += steps
                if k_found > best_k:
                    ok = save_verified_record(
                        n, coords_found, f"parallel_bitmask_ils_r{r+1}", time.monotonic() - t_all
                    )
                    if ok:
                        best_k = k_found
                        best_coords = coords_found
        log(f"[P-ILS] N={n} round {r+1}/{rounds} done ({total_steps:,} steps across {NUM_CORES} cores) -> best_k={best_k}")

    return best_k, best_coords


# =============================================================================
# TASK 1.1: CUBE-AND-CONQUER B_3-CONE PARALLEL Z3 FOR EXACT UNSAT (N = 6)
# =============================================================================
def _solve_b3_cube_worker(args: Tuple[int, int, int, float]) -> Tuple[int, str, Optional[List[Coord]], float]:
    """
    Solves a single canonical B_3-cone subproblem (orb_idx) for Q_N^3 with k queens:
      - Q(0,0,0) = True
      - Q(rep[orb_idx]) = True
      - All cells in strictly smaller B_3-orbits (idx < orb_idx) are False
      - All neighbors of (0,0,0) and rep[orb_idx] are eliminated
      - Pairwise conflict clauses + Clique-line AtMost(..., 1) + AtLeast(..., k-2)
    """
    n, k, orb_idx, timeout_sec = args
    set_param("parallel.enable", False)  # Each worker uses 1 core cleanly in ProcessPool
    t0 = time.monotonic()

    graph = TorusQueenGraph(n)
    origin_nb = graph.neighbor_sets[0]
    active_all = [i for i in range(graph.num_vertices) if i != 0 and i not in origin_nb]

    orbit_map: Dict[Coord, List[int]] = {}
    for i in active_all:
        rep = canonical_b3_rep(graph.coords[i], n)
        orbit_map.setdefault(rep, []).append(i)
    sorted_reps = sorted(orbit_map.keys())

    rep_coord = sorted_reps[orb_idx]
    rep_cell = graph.idx(*rep_coord)

    # Eliminate smaller orbits + rep_cell + neighbors of rep_cell
    forbidden: Set[int] = {0, rep_cell} | origin_nb | graph.neighbor_sets[rep_cell]
    for prev_idx in range(orb_idx):
        forbidden.update(orbit_map[sorted_reps[prev_idx]])

    rem_cells = [i for i in active_all if i not in forbidden]
    if len(rem_cells) < k - 2:
        return orb_idx, "UNSAT", None, time.monotonic() - t0

    solver = Solver()
    solver.set("timeout", max(1000, int(timeout_sec * 1000)))

    var_map = {i: Bool(f"q_{i}") for i in rem_cells}
    rem_set = set(rem_cells)

    # Binary conflict clauses
    for u in rem_cells:
        vu = var_map[u]
        for v in graph.neighbors[u]:
            if v > u and v in rem_set:
                solver.add(Or(Not(vu), Not(var_map[v])))

    # Explicit clique-line AtMost(..., 1) constraints for all 13 queen directions
    # Dramatically accelerates cardinality UNSAT proofs!
    seen_lines: Set[Tuple[int, ...]] = set()
    for i in rem_cells:
        x, y, z = graph.coords[i]
        for dx, dy, dz in DIRECTIONS_13:
            line = []
            for step in range(n):
                nx = (x + step * dx) % n
                ny = (y + step * dy) % n
                nz = (z + step * dz) % n
                idx = (nx * n + ny) * n + nz
                if idx in rem_set:
                    line.append(idx)
            if len(line) >= 3:
                key = tuple(sorted(set(line)))
                if len(key) >= 3 and key not in seen_lines:
                    seen_lines.add(key)
                    solver.add(AtMost(*[var_map[c] for c in key], 1))

    # Cardinality constraint: need k - 2 more queens beyond (0,0,0) and rep_coord
    solver.add(AtLeast(*[var_map[i] for i in rem_cells], k - 2))

    res = solver.check()
    elapsed = time.monotonic() - t0

    if res == sat:
        model = solver.model()
        coords: List[Coord] = [(0, 0, 0), rep_coord]
        for i in rem_cells:
            if is_true(model.evaluate(var_map[i], model_completion=True)):
                coords.append(graph.coords[i])
        return orb_idx, "SAT", sorted(coords)[:k], elapsed
    if res == unsat:
        return orb_idx, "UNSAT", None, elapsed
    return orb_idx, "UNKNOWN", None, elapsed


def lock_exact_unsat_cube_and_conquer(n: int, start_k: int, per_cube_timeout: float = 600.0) -> Tuple[int, bool]:
    """
    Incrementally tests k = start_k, start_k+1, ... using sound B_3-cone cube-and-conquer
    until exact UNSAT is proved across all canonical orbits.
    """
    graph = TorusQueenGraph(n)
    origin_nb = graph.neighbor_sets[0]
    active_all = [i for i in range(graph.num_vertices) if i != 0 and i not in origin_nb]
    reps = sorted({canonical_b3_rep(graph.coords[i], n) for i in active_all})
    num_cubes = len(reps)

    best_k, best_coords = load_existing_best_record(n)
    k = max(start_k, best_k + 1)

    while True:
        log(f"[C&C-Z3] N={n}: Testing k={k} across {num_cubes} B_3-canonical cubes on {NUM_CORES} cores...")
        t0 = time.monotonic()
        tasks = [(n, k, idx, per_cube_timeout) for idx in range(num_cubes)]
        sat_coords: Optional[List[Coord]] = None
        any_unknown = False
        unsat_count = 0

        with ProcessPoolExecutor(max_workers=NUM_CORES) as ex:
            futs = [ex.submit(_solve_b3_cube_worker, t) for t in tasks]
            for fut in as_completed(futs):
                orb_idx, status, coords, el = fut.result()
                if status == "SAT" and coords is not None:
                    log(f"[C&C-Z3] N={n} k={k}: Cube {orb_idx} ({reps[orb_idx]}) -> SAT in {el:.2f}s!")
                    sat_coords = coords
                    # Cancel remaining futures if possible
                    for f in futs:
                        f.cancel()
                    break
                elif status == "UNSAT":
                    unsat_count += 1
                else:
                    any_unknown = True
                    log(f"[C&C-Z3] N={n} k={k}: Cube {orb_idx} ({reps[orb_idx]}) -> UNKNOWN ({el:.1f}s)")

        wall = time.monotonic() - t0
        if sat_coords is not None:
            ok = save_verified_record(n, sat_coords, "z3_b3_cube_and_conquer", wall)
            if ok:
                best_k = len(sat_coords)
                best_coords = sat_coords
                k = best_k + 1
                continue
            else:
                return best_k, False

        if not any_unknown and unsat_count == num_cubes:
            log(f"[EXACT-PROVED] N={n}: ALL {num_cubes} B_3-canonical cubes UNSAT for k={k} in {wall:.2f}s! "
                f"PROVED alpha(Q_{n}^3) = {best_k}!")
            exact_path = RESULTS_DIR / f"exact_N{n}_alpha{best_k}.json"
            payload = {
                "N": n,
                "alpha": best_k,
                "status": "EXACT_PROVED",
                "method": "B3_canonical_cone_cube_and_conquer_z3",
                "cubes_proved_unsat": num_cubes,
                "unsat_k": k,
                "unsat_elapsed_seconds": round(wall, 3),
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "coords": [[x, y, z] for x, y, z in sorted(best_coords)],
            }
            atomic_write_text(exact_path, json.dumps(payload, indent=2))
            return best_k, True

        log(f"[C&C-Z3] N={n} k={k}: Incomplete ({unsat_count}/{num_cubes} UNSAT, wall={wall:.1f}s).")
        return best_k, False


def main() -> None:
    log("=" * 72)
    log(f"TASK 1 UPGRADE: Sub-Quadratic Regime Closure (N=6 Exact, N=9, N=10) | Cores={NUM_CORES}")
    log("=" * 72)

    # 1. N = 6: Fast Parallel ILS + Exact Cube-and-Conquer UNSAT Lock
    _, coords5 = load_existing_best_record(5)
    k6, _ = run_parallel_ils(n=6, wall_seconds=15.0, prev_coords=coords5, rounds=2)
    k6_final, exact6 = lock_exact_unsat_cube_and_conquer(n=6, start_k=k6 + 1, per_cube_timeout=300.0)
    log(f"[SUMMARY N=6] best_k={k6_final}, exact_proved={exact6}")

    # 2. N = 9: Dedicated 8-core Parallel Bitmask ILS (target k >= 31-34+)
    _, coords8 = load_existing_best_record(8)
    k9, coords9 = run_parallel_ils(n=9, wall_seconds=180.0, prev_coords=coords8, rounds=3)
    log(f"[SUMMARY N=9] best_k={k9}")

    # 3. N = 10: Addition to pipeline (target k >= 36-42+)
    k10, coords10 = run_parallel_ils(n=10, wall_seconds=180.0, prev_coords=coords9, rounds=3)
    log(f"[SUMMARY N=10] best_k={k10}")

    log("=" * 72)
    log(f"TASK 1 COMPLETE: N=6 -> {k6_final} (exact={exact6}), N=9 -> {k9}+, N=10 -> {k10}+")
    log("=" * 72)


if __name__ == "__main__":
    main()
