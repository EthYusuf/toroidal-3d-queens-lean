# Formal Discovery of Lower Bounds for Toroidal 3D Queen Graphs via Hybrid Search and Lean 4 Verification

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25244439.svg)](https://doi.org/10.5281/zenodo.25244439)
[![Concept DOI](https://img.shields.io/badge/All%20Versions%20DOI-10.5281%2Fzenodo.25243997-blue.svg)](https://doi.org/10.5281/zenodo.25243997)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)
[![Paper License: CC BY 4.0](https://img.shields.io/badge/Paper%20License-CC%20BY%204.0-lightgrey.svg)](paper/LICENSE-CC-BY-4.0.txt)
[![Lean 4](https://img.shields.io/badge/Verified%20with-Lean%204.37.0-brightgreen.svg)](results/)
[![Solver: Z3](https://img.shields.io/badge/Solver-Parallel%20Z3%205.5.0-orange.svg)](discovery_56h.py)

This repository provides a reproducible hybrid discovery pipeline (`discovery_56h.py`), verified witness datasets (`results/record_*.json`), **100% kernel-checked Lean 4 formal certificates** (`results/Verify_*.lean`), and full bilingual research manuscripts (**Turkish & English PDFs**) for the **Maximum Independent Queens Number** $\alpha(Q_N^3)$ on the 3-dimensional toroidal chessboard $Q_N^3$.

### Scientific Manuscripts (© 2026 Muhammed Yusuf Adın — CC BY 4.0)
- **English Manuscript (PDF, 7 pages, 6 figures):** [`paper/Toroidal_3D_Queens_EN.pdf`](paper/Toroidal_3D_Queens_EN.pdf)
- **Turkish Manuscript (PDF, 7 pages, 6 figures):** [`paper/Toroidal_3D_Queens_TR.pdf`](paper/Toroidal_3D_Queens_TR.pdf)
- **Cryptographic Integrity Manifest (SHA-256):** [`CHECKSUMS.sha256`](CHECKSUMS.sha256)

---

## 1. Mathematical Problem Definition

Let $N \ge 3$ be an integer. The **3D Toroidal Queen Graph** $Q_N^3 = (V, E)$ is defined on the discrete 3-torus:

$$V(Q_N^3) = (\mathbb{Z}/N\mathbb{Z})^3 = \{0, 1, \dots, N-1\}^3, \quad |V| = N^3.$$

Two distinct vertices $a = (x_1, y_1, z_1)$ and $b = (x_2, y_2, z_2)$ are adjacent (i.e., the queens attack each other) if and only if there exists a step $t \in \{1, \dots, N-1\}$ and a direction vector $v \in \{-1, 0, 1\}^3 \setminus \{(0, 0, 0)\}$ such that

$$b \equiv a + t \cdot v \pmod{N}.$$

Equivalently, letting $(dx, dy, dz) = \big((x_2 - x_1) \bmod N,\; (y_2 - y_1) \bmod N,\; (z_2 - z_1) \bmod N\big)$, an edge $\{a, b\} \in E(Q_N^3)$ exists if $(dx, dy, dz)$ lies on any of the **13 queen lines** through the origin:

- **3 Axis lines (Rook):** $(dy = 0 \land dz = 0) \lor (dx = 0 \land dz = 0) \lor (dx = 0 \land dy = 0)$
- **6 Face diagonals (Bishop):**
  - $dz = 0 \land \big(dx = dy \lor (dx + dy) \bmod N = 0\big)$
  - $dy = 0 \land \big(dx = dz \lor (dx + dz) \bmod N = 0\big)$
  - $dx = 0 \land \big(dy = dz \lor (dy + dz) \bmod N = 0\big)$
- **4 Space diagonals:**
  - $dx = dy = dz$
  - $dx = dy \land (dx + dz) \bmod N = 0$
  - $dx = dz \land (dx + dy) \bmod N = 0$
  - $dy = dz \land (dx + dy) \bmod N = 0$

We investigate the independence number $\alpha(Q_N^3)$: the maximum number of pairwise non-attacking queens on $Q_N^3$.

---

## 2. Verified Results ($N = 3 \dots 9$)

Every witness below has been independently verified in pure Python and **formally proved in Lean 4 (v4.37.0)** via kernel reduction (`by decide`, zero `sorry`, zero `axiom`, zero `native_decide`, `exit_code = 0`).

| Dimension ($N$) | Board Size ($N^3$) | Discovered Value $\alpha(Q_N^3)$ | Proof Status | Discovery Source | Witness JSON | Lean 4 Certificate (`exit_code = 0`) |
| :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| **3** | 27 | **1** | Exact (UNSAT) | Trivial + Z3 UNSAT (`0.00s`) | [`record_N3_k1.json`](results/record_N3_k1.json) | [`Verify_N3_k1.lean`](results/Verify_N3_k1.lean) |
| **4** | 64 | **4** | Exact (UNSAT) | Modular 2D + Z3 UNSAT (`0.44s`) | [`record_N4_k4.json`](results/record_N4_k4.json) | [`Verify_N4_k4.lean`](results/Verify_N4_k4.lean) |
| **5** | 125 | **7** | Exact (UNSAT) | Modular 1D + Z3 UNSAT (`0.30s`) | [`record_N5_k7.json`](results/record_N5_k7.json) | [`Verify_N5_k7.lean`](results/Verify_N5_k7.lean) |
| **6** | 216 | **8+** | Lower Bound | Pattern Lifting (`0.08s`) | [`record_N6_k8.json`](results/record_N6_k8.json) | [`Verify_N6_k8.lean`](results/Verify_N6_k8.lean) |
| **7** | 343 | **19+** | Lower Bound | Parallel Z3 (`1743.08s`) | [`record_N7_k19.json`](results/record_N7_k19.json) | [`Verify_N7_k19.lean`](results/Verify_N7_k19.lean) |
| **8** | 512 | **26+** | Lower Bound | Modular + ILS (`0.64s`) | [`record_N8_k26.json`](results/record_N8_k26.json) | [`Verify_N8_k26.lean`](results/Verify_N8_k26.lean) |
| **9** | 729 | **27+** | Lower Bound | $N=8 \to 9$ Lifting (`0.11s`) | [`record_N9_k27.json`](results/record_N9_k27.json) | [`Verify_N9_k27.lean`](results/Verify_N9_k27.lean) |

*Note:* All 20 generated certificates in `results/Verify_N*.lean` (including intermediate records) passed `lean` compilation with `TOTAL=20, FAILED=0`.

---

## 3. Methodology (`discovery_56h.py`)

1. **Multi-Core Parallel Z3:** Uses `parallel.enable = True` and `parallel.threads.max = os.cpu_count()` with binary conflict clauses and native `AtLeast` cardinality constraints.
2. **Hybrid Modular Warm-Start & ILS:** Scans 1D linear/affine modular curves $(x, ax \bmod N, bx \bmod N)$, 2D affine planes $(x, y, (ax + by) \bmod N)$, hyperplane cosets, and lifted $(N-1) \to N$ patterns, refined via greedy minimum-degree extension and 1-to-2 swap Iterated Local Search (ILS).
3. **Sound Symmetry Breaking:** Fixes the first queen at $(0, 0, 0)$ (translation transitivity) and restricts the lexicographically minimal $B_3$-orbit second queen to the canonical octahedral cone $0 \le x_2 \le y_2 \le z_2 \le \lfloor N/2 \rfloor$, reducing the search space by up to $48 N^3$ without losing completeness.
4. **Independent Verification & Lean 4 Certification:** Every SAT witness is checked by a zero-dependency pure-Python modular verifier before atomic disk persistence (`.json`) and self-contained Lean 4 certificate emission (`.lean`).

---

## 4. Reproducing & Verifying

### Requirements
- Python 3.10+ with `z3-solver` (`pip install z3-solver`)
- [Lean 4](https://lean-lang.org/) (`elan`, tested with Lean `v4.37.0`) — no Mathlib dependency required.

### Run the Discovery Pipeline
```bash
python discovery_56h.py
```

### Verify All Lean 4 Certificates (`exit_code = 0`)

**PowerShell (Windows):**
```powershell
Get-ChildItem results\Verify_N*.lean | Sort-Object Name | ForEach-Object {
    lean $_.FullName
    if ($LASTEXITCODE -ne 0) { throw "Verification failed: $($_.Name)" }
    Write-Host "OK (exit_code=0): $($_.Name)"
}
```

**Bash (Linux / macOS / WSL):**
```bash
for f in results/Verify_N*.lean; do
    lean "$f" && echo "OK (exit_code=0): $f" || exit 1
done
```

**Verify Individual Key Records:**
```bash
lean results/Verify_N7_k19.lean
lean results/Verify_N8_k26.lean
lean results/Verify_N9_k27.lean
```

---

## 5. Repository Structure

```text
.
├── discovery_56h.py        # Hybrid modular warm-start + parallel Z3 + Lean 4 certificate generator
├── results/
│   ├── record_N*_k*.json   # Independently verified witness coordinates and metadata
│   ├── Verify_N*_k*.lean   # Self-contained Lean 4 formal proofs (by decide, exit_code=0)
│   ├── exact_N*_alpha*.json# Exact UNSAT proof summaries for N = 3, 4, 5
│   ├── summary_56h.json    # Aggregated run summary
│   └── search_log.txt      # Timestamped search log
├── CITATION.cff            # Zenodo / GitHub citation metadata (CFF 1.2.0)
├── LICENSE                 # MIT License
├── README.md               # Project documentation
└── .gitignore
```

---

## 6. Citation

If you use this work, please cite it using [`CITATION.cff`](CITATION.cff) or the following BibTeX entry:

```bibtex
@software{toroidal_3d_queens_lean_2026,
  author       = {Adın, Muhammed Yusuf},
  title        = {Formal Discovery of Lower Bounds for Toroidal 3D Queen Graphs via Hybrid Search and Lean 4 Verification},
  year         = {2026},
  month        = dec,
  version      = {1.0.0},
  doi          = {10.5281/zenodo.25243998},
  license      = {MIT},
  url          = {https://doi.org/10.5281/zenodo.25243998}
}
```
