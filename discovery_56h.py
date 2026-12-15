#!/usr/bin/env python3
"""
discovery_56h.py
56-Hour Automated Discovery Engine for Maximum Independent Queens on the 3D Torus Q_N^3.
Combines:
  1. Multi-core Parallel Z3 SAT/PB Solving
  2. Modular Affine Warm-Start (1D/2D templates + N-1->N lifting) + Bitmask Local Search
  3. Sound Translation + Octahedral (B_3) Canonical Cone Symmetry Breaking
  4. Incremental k-Search with 56-Hour Budget & Dynamic Timeouts (N = 3..9)
  5. Instant Atomic Disk Persistence + Independent Pure-Python Modular Verifier
  6. Automatic Self-Contained Lean 4 Formal Proof Certificate Generation (.lean)
"""

import json
import os
import random
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from z3 import (
    AtLeast,
    Bool,
    Implies,
    Not,
    Or,
    Solver,
    is_true,
    sat,
    set_param,
    unknown,
    unsat,
)

# =============================================================================
# 1. MULTI-CORE PARALLEL Z3 CONFIGURATION
# =============================================================================
NUM_THREADS = max(1, os.cpu_count() or 1)
set_param("parallel.enable", True)
set_param("parallel.threads.max", NUM_THREADS)

# =============================================================================
# GLOBAL CONSTANTS & 56-HOUR BUDGET ARCHITECTURE
# =============================================================================
RESULTS_DIR = Path("results")
LOG_FILE = RESULTS_DIR / "search_log.txt"
SUMMARY_FILE = RESULTS_DIR / "summary_56h.json"

TOTAL_BUDGET_SECONDS = 56 * 3600  # 201,600 s

# Per-N base time budgets (seconds):
# N=3..6: 15 min total (900 s), N=7: 10 h (36,000 s), N=8: 22 h (79,200 s), N=9: 23 h (82,800 s)
BASE_BUDGETS_SECONDS: Dict[int, int] = {
    3: 60,
    4: 120,
    5: 300,
    6: 420,
    7: 10 * 3600,
    8: 18 * 3600,
    9: 14 * 3600,
    10: 13 * 3600,
}

# Warm-start local search time caps (seconds) per N
WARM_START_SECONDS: Dict[int, float] = {
    3: 0.5,
    4: 1.0,
    5: 3.0,
    6: 6.0,
    7: 25.0,
    8: 60.0,
    9: 90.0,
    10: 120.0,
}

# 13 canonical 3D queen directions (3 axes + 6 face diagonals + 4 space diagonals)
DIRECTIONS_13: Tuple[Tuple[int, int, int], ...] = (
    (1, 0, 0),
    (0, 1, 0),
    (0, 0, 1),
    (1, 1, 0),
    (1, -1, 0),
    (1, 0, 1),
    (1, 0, -1),
    (0, 1, 1),
    (0, 1, -1),
    (1, 1, 1),
    (1, 1, -1),
    (1, -1, 1),
    (-1, 1, 1),
)

Coord = Tuple[int, int, int]


# =============================================================================
# LOGGING & ATOMIC FILE I/O
# =============================================================================
def ensure_results_dir() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def log(msg: str) -> None:
    ensure_results_dir()
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
        f.flush()


def atomic_write_text(path: Path, content: str) -> None:
    ensure_results_dir()
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


# =============================================================================
# 5. INDEPENDENT PURE-PYTHON VERIFIER (ZERO Z3 DEPENDENCY)
# =============================================================================
def attacks_torus_independent(n: int, a: Coord, b: Coord) -> bool:
    if a == b:
        return True
    dx = (b[0] - a[0]) % n
    dy = (b[1] - a[1]) % n
    dz = (b[2] - a[2]) % n

    # 3 Axis lines
    if (dy == 0 and dz == 0) or (dx == 0 and dz == 0) or (dx == 0 and dy == 0):
        return True

    # 6 Face diagonal lines
    if dz == 0 and (dx == dy or (dx + dy) % n == 0):
        return True
    if dy == 0 and (dx == dz or (dx + dz) % n == 0):
        return True
    if dx == 0 and (dy == dz or (dy + dz) % n == 0):
        return True

    # 4 Space diagonal lines
    if dx == dy and dy == dz:
        return True
    if dx == dy and (dx + dz) % n == 0:
        return True
    if dx == dz and (dx + dy) % n == 0:
        return True
    if dy == dz and (dx + dy) % n == 0:
        return True

    return False


def verify_independent_queens(n: int, coords: Sequence[Coord]) -> Tuple[bool, str]:
    if n < 1:
        return False, f"Invalid board dimension N={n}"
    seen: Set[Coord] = set()
    for idx, c in enumerate(coords):
        if len(c) != 3:
            return False, f"Coordinate at index {idx} does not have length 3: {c}"
        x, y, z = c
        if not (isinstance(x, int) and isinstance(y, int) and isinstance(z, int)):
            return False, f"Non-integer coordinate at index {idx}: {c}"
        if not (0 <= x < n and 0 <= y < n and 0 <= z < n):
            return False, f"Out-of-bounds coordinate at index {idx}: {c} for N={n}"
        if c in seen:
            return False, f"Duplicate coordinate: {c}"
        seen.add(c)

    m = len(coords)
    for i in range(m):
        ci = coords[i]
        for j in range(i + 1, m):
            cj = coords[j]
            if attacks_torus_independent(n, ci, cj):
                return False, f"Conflict detected between {ci} and {cj} on Q_{n}^3"

    return True, "OK"


# =============================================================================
# 6. AUTOMATIC LEAN 4 CERTIFICATE GENERATOR
# =============================================================================
def generate_lean4_certificate(n: int, coords: Sequence[Coord]) -> Path:
    k = len(coords)
    sorted_coords = sorted(coords)
    lean_path = RESULTS_DIR / f"Verify_N{n}_k{k}.lean"

    coord_lines = ",\n".join(
        f"  {{ x := {x}, y := {y}, z := {z} }}" for (x, y, z) in sorted_coords
    )

    lean_code = f"""-- Auto-generated Lean 4 formal verification certificate
-- 3D Torus Independent Queens: Q_{n}^3, k = {k}
-- Generated: {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")}

set_option maxHeartbeats 4000000

structure Coord3D where
  x : Nat
  y : Nat
  z : Nat
  deriving DecidableEq, BEq, Repr

def inBounds (n : Nat) (c : Coord3D) : Bool :=
  c.x < n && c.y < n && c.z < n

def modDiff (n a b : Nat) : Nat :=
  (b + n - a) % n

def attacksTorus (n : Nat) (a b : Coord3D) : Bool :=
  if a == b then true
  else
    let dx := modDiff n a.x b.x
    let dy := modDiff n a.y b.y
    let dz := modDiff n a.z b.z
    let axis :=
      (dy == 0 && dz == 0) ||
      (dx == 0 && dz == 0) ||
      (dx == 0 && dy == 0)
    let faceDiag :=
      (dz == 0 && (dx == dy || (dx + dy) % n == 0)) ||
      (dy == 0 && (dx == dz || (dx + dz) % n == 0)) ||
      (dx == 0 && (dy == dz || (dy + dz) % n == 0))
    let spaceDiag :=
      (dx == dy && dy == dz) ||
      (dx == dy && (dx + dz) % n == 0) ||
      (dx == dz && (dx + dy) % n == 0) ||
      (dy == dz && (dx + dy) % n == 0)
    axis || faceDiag || spaceDiag

def checkPairs (n : Nat) : List Coord3D -> Bool
  | [] => true
  | c :: cs => cs.all (fun other => !attacksTorus n c other) && checkPairs n cs

def isValidPlacement (n : Nat) (coords : List Coord3D) : Bool :=
  coords.all (inBounds n) && checkPairs n coords

def coords : List Coord3D := [
{coord_lines}
]

theorem record_N{n}_k{k}_count : coords.length = {k} := by decide

theorem record_N{n}_k{k}_valid : isValidPlacement {n} coords = true := by decide
"""
    atomic_write_text(lean_path, lean_code)
    return lean_path


def save_verified_record(
    n: int,
    coords: Sequence[Coord],
    source: str,
    elapsed_seconds: float,
) -> bool:
    sorted_coords = sorted(set((int(x), int(y), int(z)) for x, y, z in coords))
    ok, reason = verify_independent_queens(n, sorted_coords)
    if not ok:
        log(f"[ERROR] N={n} k={len(sorted_coords)} FAILED independent verification ({source}): {reason}")
        return False

    k = len(sorted_coords)
    lean_path = generate_lean4_certificate(n, sorted_coords)
    json_path = RESULTS_DIR / f"record_N{n}_k{k}.json"

    payload = {
        "N": n,
        "k": k,
        "status": "SAT",
        "source": source,
        "elapsed_seconds": round(elapsed_seconds, 3),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "verified_independent": True,
        "lean_certificate": str(lean_path.as_posix()),
        "coords": [[x, y, z] for x, y, z in sorted_coords],
    }
    atomic_write_text(json_path, json.dumps(payload, indent=2))
    log(
        f"[RECORD] N={n} k={k} VERIFIED ({source}, {elapsed_seconds:.2f}s) -> "
        f"{json_path.as_posix()} & {lean_path.as_posix()}"
    )
    return True


def load_existing_best_record(n: int) -> Tuple[int, List[Coord]]:
    ensure_results_dir()
    pattern = re.compile(rf"^record_N{n}_k(\d+)\.json$")
    best_k = 0
    best_coords: List[Coord] = []
    for p in RESULTS_DIR.iterdir():
        m = pattern.match(p.name)
        if not m:
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            coords = [tuple(int(v) for v in c) for c in data.get("coords", [])]
            ok, _ = verify_independent_queens(n, coords)
            if ok and len(coords) > best_k:
                best_k = len(coords)
                best_coords = coords
        except Exception:
            continue
    return best_k, best_coords


# =============================================================================
# GRAPH PRECOMPUTATION FOR Q_N^3
# =============================================================================
class TorusQueenGraph:
    def __init__(self, n: int) -> None:
        self.n = n
        self.num_vertices = n ** 3
        self.coords: List[Coord] = [
            (x, y, z) for x in range(n) for y in range(n) for z in range(n)
        ]
        self.neighbors: List[Tuple[int, ...]] = []
        self.neighbor_sets: List[Set[int]] = []
        self.attack_masks: List[int] = []

        for idx, (x, y, z) in enumerate(self.coords):
            nb_set: Set[int] = set()
            for dx, dy, dz in DIRECTIONS_13:
                for step in range(1, n):
                    nx = (x + step * dx) % n
                    ny = (y + step * dy) % n
                    nz = (z + step * dz) % n
                    nidx = (nx * n + ny) * n + nz
                    if nidx != idx:
                        nb_set.add(nidx)
            nb_tuple = tuple(sorted(nb_set))
            self.neighbors.append(nb_tuple)
            self.neighbor_sets.append(nb_set)
            mask = 1 << idx
            for u in nb_tuple:
                mask |= 1 << u
            self.attack_masks.append(mask)

    def idx(self, x: int, y: int, z: int) -> int:
        return (x * self.n + y) * self.n + z


# =============================================================================
# 2. HYBRID WARM-START (MODULAR TEMPLATES + LIFTING + LOCAL SEARCH)
# =============================================================================
def greedy_extend(graph: TorusQueenGraph, seed_indices: Sequence[int], rng: random.Random) -> List[int]:
    n_v = graph.num_vertices
    attack_count = [0] * n_v
    selected: List[int] = []

    for v in seed_indices:
        if attack_count[v] == 0:
            selected.append(v)
            attack_count[v] += 1
            for u in graph.neighbors[v]:
                attack_count[u] += 1

    free = [v for v in range(n_v) if attack_count[v] == 0]
    while free:
        best_score = 10**9
        best_candidates: List[int] = []
        free_set = set(free)
        for v in free:
            score = 0
            for u in graph.neighbors[v]:
                if u in free_set:
                    score += 1
            if score < best_score:
                best_score = score
                best_candidates = [v]
            elif score == best_score:
                best_candidates.append(v)
        chosen = rng.choice(best_candidates)
        selected.append(chosen)
        attack_count[chosen] += 1
        for u in graph.neighbors[chosen]:
            attack_count[u] += 1
        free = [v for v in free if attack_count[v] == 0]

    return selected


def one_to_two_improve(graph: TorusQueenGraph, selected: List[int], rng: random.Random) -> List[int]:
    n_v = graph.num_vertices
    attack_count = [0] * n_v
    cur = list(selected)

    for v in cur:
        attack_count[v] += 1
        for u in graph.neighbors[v]:
            attack_count[u] += 1

    improved = True
    while improved:
        improved = False
        free_now = [v for v in range(n_v) if attack_count[v] == 0]
        if free_now:
            v = rng.choice(free_now)
            cur.append(v)
            attack_count[v] += 1
            for u in graph.neighbors[v]:
                attack_count[u] += 1
            improved = True
            continue

        order = list(range(len(cur)))
        rng.shuffle(order)
        for pos in order:
            q = cur[pos]
            attack_count[q] -= 1
            for u in graph.neighbors[q]:
                attack_count[u] -= 1

            candidates = [u for u in graph.neighbors[q] if attack_count[u] == 0]
            if len(candidates) >= 2:
                found_pair: Optional[Tuple[int, int]] = None
                c_len = len(candidates)
                for i in range(c_len):
                    u1 = candidates[i]
                    nb1 = graph.neighbor_sets[u1]
                    for j in range(i + 1, c_len):
                        u2 = candidates[j]
                        if u2 not in nb1:
                            found_pair = (u1, u2)
                            break
                    if found_pair is not None:
                        break

                if found_pair is not None:
                    u1, u2 = found_pair
                    cur.pop(pos)
                    cur.append(u1)
                    cur.append(u2)
                    for w in (u1, u2):
                        attack_count[w] += 1
                        for nb in graph.neighbors[w]:
                            attack_count[nb] += 1
                    improved = True
                    break

            attack_count[q] += 1
            for u in graph.neighbors[q]:
                attack_count[u] += 1

    return cur


def modular_presearch_seeds(
    graph: TorusQueenGraph,
    prev_n_coords: Optional[List[Coord]] = None,
) -> List[Tuple[str, List[int]]]:
    n = graph.n
    seeds: List[Tuple[str, List[int]]] = []

    # A. 1D linear/affine modular curves: (x, (a*x) % n, (b*x) % n)
    best_1d: List[int] = []
    for a in range(n):
        for b in range(n):
            curve = [graph.idx(x, (a * x) % n, (b * x) % n) for x in range(n)]
            valid: List[int] = []
            for v in curve:
                if all(v not in graph.neighbor_sets[u] and v != u for u in valid):
                    valid.append(v)
            if len(valid) > len(best_1d):
                best_1d = valid
            if len(valid) >= max(2, n - 2):
                seeds.append((f"mod1d_a{a}_b{b}", valid))
    if best_1d:
        seeds.append(("mod1d_best", best_1d))

    # B. 2D affine modular planes: (x, y, (a*x + b*y) % n)
    best_2d: List[int] = []
    for a in range(n):
        for b in range(n):
            plane = [
                graph.idx(x, y, (a * x + b * y) % n)
                for x in range(n)
                for y in range(n)
            ]
            valid_plane: List[int] = []
            blocked = 0
            for v in plane:
                if not ((blocked >> v) & 1):
                    valid_plane.append(v)
                    blocked |= graph.attack_masks[v]
            if len(valid_plane) > len(best_2d):
                best_2d = valid_plane
            if len(valid_plane) >= max(3, n):
                seeds.append((f"mod2d_a{a}_b{b}", valid_plane))
    if best_2d:
        seeds.append(("mod2d_best", best_2d))

    # C. Modular hyperplane cosets: (a*x + b*y + c*z) % n == 0
    for a in range(1, n):
        for b in range(a, n):
            for c in range(b, n):
                coset = [
                    graph.idx(x, y, z)
                    for x in range(n)
                    for y in range(n)
                    for z in range(n)
                    if (a * x + b * y + c * z) % n == 0
                ]
                if len(coset) <= n * n:
                    valid_coset: List[int] = []
                    blocked = 0
                    for v in coset:
                        if not ((blocked >> v) & 1):
                            valid_coset.append(v)
                            blocked |= graph.attack_masks[v]
                    if len(valid_coset) >= max(3, n):
                        seeds.append((f"coset_{a}_{b}_{c}", valid_coset))

    # D. Pattern lifting from previous N (especially N=8 -> N=9 symmetry/modular hint)
    if prev_n_coords:
        lifted_raw = [
            graph.idx(x % n, y % n, z % n)
            for (x, y, z) in prev_n_coords
        ]
        valid_lifted: List[int] = []
        blocked = 0
        for v in lifted_raw:
            if not ((blocked >> v) & 1):
                valid_lifted.append(v)
                blocked |= graph.attack_masks[v]
        if valid_lifted:
            seeds.append(("lifted_prev_N", valid_lifted))

        for mult in range(2, n):
            lifted_scaled = [
                graph.idx((mult * x) % n, (mult * y) % n, (mult * z) % n)
                for (x, y, z) in prev_n_coords
            ]
            valid_sc: List[int] = []
            blocked = 0
            for v in lifted_scaled:
                if not ((blocked >> v) & 1):
                    valid_sc.append(v)
                    blocked |= graph.attack_masks[v]
            if len(valid_sc) >= len(valid_lifted):
                seeds.append((f"lifted_prev_N_m{mult}", valid_sc))

    seeds.sort(key=lambda item: len(item[1]), reverse=True)
    return seeds[:40]


def run_hybrid_warm_start(
    graph: TorusQueenGraph,
    time_limit: float,
    initial_best_k: int,
    initial_best_coords: List[Coord],
    prev_n_coords: Optional[List[Coord]] = None,
) -> Tuple[int, List[Coord]]:
    n = graph.n
    t0 = time.monotonic()
    rng = random.Random(42000 + n)

    best_k = initial_best_k
    best_coords = list(initial_best_coords)

    if best_k < 1:
        best_k = 1
        best_coords = [(0, 0, 0)]
        save_verified_record(n, best_coords, "trivial_origin", time.monotonic() - t0)

    log(f"[WARM-START] N={n}: Scanning 1D/2D modular templates + local search (budget={time_limit:.1f}s)...")
    seeds = modular_presearch_seeds(graph, prev_n_coords=prev_n_coords)

    best_indices: List[int] = [graph.idx(*c) for c in best_coords]
    for label, seed in seeds:
        if time.monotonic() - t0 > time_limit:
            break
        extended = greedy_extend(graph, seed, rng)
        improved = one_to_two_improve(graph, extended, rng)
        if len(improved) > best_k:
            best_k = len(improved)
            best_indices = list(improved)
            best_coords = [graph.coords[i] for i in best_indices]
            save_verified_record(n, best_coords, f"warm_start_{label}", time.monotonic() - t0)

    iters = 0
    current = list(best_indices)
    while time.monotonic() - t0 < time_limit:
        iters += 1
        if len(current) > 2 and rng.random() < 0.85:
            base = best_indices if rng.random() < 0.6 else current
            drop_cnt = rng.randint(1, min(3, max(1, len(base) // 4)))
            kept = list(base)
            for _ in range(drop_cnt):
                kept.pop(rng.randrange(len(kept)))
            candidate = greedy_extend(graph, kept, rng)
        else:
            candidate = greedy_extend(graph, [0], rng)

        candidate = one_to_two_improve(graph, candidate, rng)
        if len(candidate) >= len(current):
            current = candidate
        if len(candidate) > best_k:
            best_k = len(candidate)
            best_indices = list(candidate)
            best_coords = [graph.coords[i] for i in best_indices]
            save_verified_record(
                n, best_coords, f"warm_start_ils_iter{iters}", time.monotonic() - t0
            )

    log(
        f"[WARM-START] N={n} finished in {time.monotonic() - t0:.2f}s "
        f"({iters} ILS iterations). Starting record best_k = {best_k}"
    )
    return best_k, best_coords


# =============================================================================
# 3. ADVANCED SYMMETRY BREAKING & PARALLEL Z3 SOLVER
# =============================================================================
def canonical_b3_rep(c: Coord, n: int) -> Coord:
    x, y, z = c
    rx = min(x, (n - x) % n)
    ry = min(y, (n - y) % n)
    rz = min(z, (n - z) % n)
    s = sorted((rx, ry, rz))
    return (s[0], s[1], s[2])


def solve_z3_exact_k(
    graph: TorusQueenGraph,
    k: int,
    timeout_seconds: float,
) -> Tuple[str, Optional[List[Coord]], float]:
    """
    Checks whether Q_N^3 admits an independent set of size >= k using Parallel Z3
    with sound translation + octahedral (B_3) canonical-cone symmetry breaking.
    Returns: (status_str in {"SAT", "UNSAT", "UNKNOWN"}, coords_or_None, elapsed_sec)
    """
    n = graph.n
    t0 = time.monotonic()

    if k <= 1:
        return "SAT", [(0, 0, 0)], time.monotonic() - t0

    origin_neighbors = graph.neighbor_sets[0]
    active_cells = [
        i for i in range(graph.num_vertices) if i != 0 and i not in origin_neighbors
    ]

    if len(active_cells) < k - 1:
        return "UNSAT", None, time.monotonic() - t0

    solver = Solver()
    timeout_ms = max(1000, int(timeout_seconds * 1000))
    solver.set("timeout", timeout_ms)

    var_map: Dict[int, object] = {}
    for i in active_cells:
        x, y, z = graph.coords[i]
        var_map[i] = Bool(f"q_{x}_{y}_{z}")

    for u in active_cells:
        vu = var_map[u]
        for v in graph.neighbors[u]:
            if v > u and v in var_map:
                solver.add(Or(Not(vu), Not(var_map[v])))

    orbit_map: Dict[Coord, List[int]] = {}
    for i in active_cells:
        rep = canonical_b3_rep(graph.coords[i], n)
        orbit_map.setdefault(rep, []).append(i)

    sorted_reps = sorted(orbit_map.keys())
    if not sorted_reps:
        return "UNSAT", None, time.monotonic() - t0

    min_orb_vars = [Bool(f"min_orb_{idx}") for idx in range(len(sorted_reps))]
    solver.add(Or(min_orb_vars))

    orb_used_vars = [Bool(f"orb_used_{idx}") for idx in range(len(sorted_reps))]
    for idx, rep in enumerate(sorted_reps):
        members = orbit_map[rep]
        for cell in members:
            solver.add(Implies(var_map[cell], orb_used_vars[idx]))

    for idx, rep in enumerate(sorted_reps):
        rep_idx = graph.idx(*rep)
        solver.add(Implies(min_orb_vars[idx], var_map[rep_idx]))
        for prev_idx in range(idx):
            solver.add(Implies(min_orb_vars[idx], Not(orb_used_vars[prev_idx])))

    active_vars = [var_map[i] for i in active_cells]
    solver.add(AtLeast(*active_vars, k - 1))

    result = solver.check()
    elapsed = time.monotonic() - t0

    if result == sat:
        model = solver.model()
        coords: List[Coord] = [(0, 0, 0)]
        for i in active_cells:
            if is_true(model.evaluate(var_map[i], model_completion=True)):
                coords.append(graph.coords[i])
        coords = sorted(coords)[:k]
        return "SAT", coords, elapsed
    if result == unsat:
        return "UNSAT", None, elapsed
    return "UNKNOWN", None, elapsed


# =============================================================================
# 4. 56-HOUR ORCHESTRATOR WITH INCREMENTAL SEARCH & DYNAMIC TIMEOUTS
# =============================================================================
def compute_step_timeout(n: int, remaining_n_budget: float, remaining_global: float) -> float:
    available = min(remaining_n_budget, remaining_global)
    if available <= 0:
        return 0.0
    if n <= 6:
        return available
    if n == 7:
        return available
    return min(available, 6 * 3600.0)


def main() -> None:
    ensure_results_dir()
    global_start = time.monotonic()
    global_deadline = global_start + TOTAL_BUDGET_SECONDS

    log("=" * 72)
    log(
        f"Starting 56-Hour 3D Torus Independent Queens Discovery "
        f"(Parallel Z3 threads={NUM_THREADS})"
    )
    log("=" * 72)

    summary: Dict[str, object] = {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "cpu_threads": NUM_THREADS,
        "total_budget_hours": 56,
        "results": {},
    }

    target_ns = [3, 4, 5, 6, 7, 8, 9, 10]
    prev_n_coords: Optional[List[Coord]] = None
    rollover_seconds = 0.0

    try:
        for idx_n, n in enumerate(target_ns):
            remaining_global = global_deadline - time.monotonic()
            if remaining_global <= 10.0:
                log("[BUDGET] Global 56-hour budget exhausted. Stopping cleanly.")
                break

            n_start = time.monotonic()
            base_budget = float(BASE_BUDGETS_SECONDS[n])
            if n >= 7 and rollover_seconds > 0:
                remaining_major = len([x for x in target_ns[idx_n:] if x >= 7])
                bonus = rollover_seconds / max(1, remaining_major)
                rollover_seconds -= bonus
                n_budget = min(base_budget + bonus, remaining_global)
            else:
                n_budget = min(base_budget, remaining_global)

            n_deadline = n_start + n_budget
            log(
                f"\n--- TARGET N={n} (Budget: {n_budget / 3600.0:.2f} h | "
                f"Global Remaining: {remaining_global / 3600.0:.2f} h) ---"
            )

            graph = TorusQueenGraph(n)

            best_k, best_coords = load_existing_best_record(n)
            if best_k > 0:
                log(f"[RESUME] N={n}: Loaded verified record k={best_k} from disk.")

            warm_limit = min(WARM_START_SECONDS[n], max(1.0, (n_deadline - time.monotonic()) * 0.25))
            best_k, best_coords = run_hybrid_warm_start(
                graph=graph,
                time_limit=warm_limit,
                initial_best_k=best_k,
                initial_best_coords=best_coords,
                prev_n_coords=prev_n_coords,
            )

            proved_exact = False
            k = best_k + 1
            while True:
                now = time.monotonic()
                rem_n = n_deadline - now
                rem_g = global_deadline - now
                if rem_n <= 5.0 or rem_g <= 5.0:
                    log(f"[TIMEOUT] N={n}: Budget reached at best_k={best_k}. Moving to next N.")
                    break

                step_timeout = compute_step_timeout(n, rem_n, rem_g)
                log(
                    f"[Z3] N={n}: Testing k={k} "
                    f"(step timeout={step_timeout:.1f}s, remaining N-budget={rem_n:.1f}s)..."
                )

                status, coords, elapsed = solve_z3_exact_k(graph, k, step_timeout)

                if status == "SAT" and coords is not None:
                    saved = save_verified_record(n, coords, "z3_parallel", elapsed)
                    if saved:
                        best_k = len(coords)
                        best_coords = coords
                        k = best_k + 1
                    else:
                        log(f"[ERROR] N={n} k={k}: Z3 SAT failed independent verifier! Aborting N={n}.")
                        break
                elif status == "UNSAT":
                    proved_exact = True
                    log(
                        f"[EXACT] N={n}: k={k} is UNSAT ({elapsed:.2f}s). "
                        f"PROVED alpha(Q_{n}^3) = {best_k}!"
                    )
                    exact_path = RESULTS_DIR / f"exact_N{n}_alpha{best_k}.json"
                    exact_payload = {
                        "N": n,
                        "alpha": best_k,
                        "status": "EXACT_PROVED",
                        "unsat_k": k,
                        "unsat_elapsed_seconds": round(elapsed, 3),
                        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                        "coords": [[x, y, z] for x, y, z in sorted(best_coords)],
                    }
                    atomic_write_text(exact_path, json.dumps(exact_payload, indent=2))
                    break
                else:
                    log(
                        f"[UNKNOWN] N={n}: k={k} timed out after {elapsed:.2f}s. "
                        f"Current best lower bound: k={best_k}. Moving to next N."
                    )
                    break

            unused_n = max(0.0, n_deadline - time.monotonic())
            rollover_seconds += unused_n
            prev_n_coords = list(best_coords)

            summary["results"][str(n)] = {
                "best_k": best_k,
                "proved_exact": proved_exact,
                "elapsed_seconds": round(time.monotonic() - n_start, 2),
                "record_file": f"results/record_N{n}_k{best_k}.json",
                "lean_file": f"results/Verify_N{n}_k{best_k}.lean",
            }
            summary["updated_utc"] = datetime.now(timezone.utc).isoformat()
            atomic_write_text(SUMMARY_FILE, json.dumps(summary, indent=2))

    except KeyboardInterrupt:
        log("[INTERRUPTED] Run stopped by user (KeyboardInterrupt). All verified records are saved.")
    finally:
        total_elapsed = time.monotonic() - global_start
        summary["finished_utc"] = datetime.now(timezone.utc).isoformat()
        summary["total_elapsed_seconds"] = round(total_elapsed, 2)
        atomic_write_text(SUMMARY_FILE, json.dumps(summary, indent=2))
        log(f"Discovery run ended. Total elapsed: {total_elapsed / 3600.0:.2f} hours.")


if __name__ == "__main__":
    main()
