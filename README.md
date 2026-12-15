# Formal Discovery of Independence Bounds for Toroidal 3D Queen Graphs ($Q_N^3$) via Hybrid Modular-SAT Search and Lean 4 Verification

[![Concept DOI](https://img.shields.io/badge/Zenodo%20Concept%20DOI-10.5281%2Fzenodo.25243997-blue.svg)](https://doi.org/10.5281/zenodo.25243997)
[![Latest DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25244439.svg)](https://doi.org/10.5281/zenodo.25244439)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)
[![Paper License: CC BY 4.0](https://img.shields.io/badge/Paper%20License-CC%20BY%204.0-lightgrey.svg)](paper/LICENSE-CC-BY-4.0.txt)
[![Lean 4](https://img.shields.io/badge/Verified%20with-Lean%204.37.0%20(22%2F22)-brightgreen.svg)](results/)
[![Solver: Z3](https://img.shields.io/badge/Solver-Parallel%20Z3%205.5.0-orange.svg)](discovery_56h.py)

**Author:** Muhammed Yusuf Adın (`© 2026 Muhammed Yusuf Adın`)

To the best of our knowledge, this repository provides the **first self-contained, kernel-verified Lean 4 formal certificates and unified $B_3$-symmetry-broken Z3 discovery pipeline** for the **3D Toroidal Queen Graph** $Q_N^3 = ((\mathbb{Z}/N\mathbb{Z})^3, E)$ across the entire sub-quadratic regime $N \in \{3, \dots, 10\}$ where $\gcd(N, 210) > 1$.

### Scientific Manuscripts & Provenance (© 2026 Muhammed Yusuf Adın — CC BY 4.0)
- **Publication-Ready English LaTeX PDF (`article` class, 7 pages, 6 figures):** [`paper/Toroidal_3D_Queens_EN.pdf`](paper/Toroidal_3D_Queens_EN.pdf) (Source: [`paper/paper_en.tex`](paper/paper_en.tex))
- **Publication-Ready Turkish LaTeX PDF (`article` class, 7 pages, 6 figures):** [`paper/Toroidal_3D_Queens_TR.pdf`](paper/Toroidal_3D_Queens_TR.pdf) (Source: [`paper/paper_tr.tex`](paper/paper_tr.tex))
- **Cryptographic Integrity Manifest (SHA-256):** [`CHECKSUMS.sha256`](CHECKSUMS.sha256)

---

## 1. Complete Sub-Quadratic Regime Results ($N = 3 \dots 10$)

Building on the modular affine lattice characterization of Klarner (1967) and Barr & Rao (2006) ($\gcd(N, 210) = 1 \Rightarrow \alpha(Q_N^3) = N^2$), we establish the exact divisibility-by-3 clique-partition upper bound **Theorem 2** ($\alpha(Q_{3m}^3) \le m^3$ for all $m \ge 1$) and close **5 of 8 sub-quadratic dimensions exactly** ($N = 3, 4, 5, 6, 9$) alongside strong verified lower bounds for $N = 7, 8, 10$.

Every certificate below was compiled with **Lean v4.37.0** via pure kernel reduction (`by decide`, zero `sorry`, zero `axiom`, zero `native_decide`, `TOTAL = 22, FAILED = 0, FORBIDDEN = 0`).

| Dimension ($N$) | Vertices ($N^3$) | $\alpha(Q_N^3)$ | Status | Density ($k / N^2$) | Discovery / Upper Bound | Witness JSON | Lean 4 Certificate (`exit_code = 0`) | Kernel Time |
| :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :---: |
| **3** | 27 | **1** | **Exact** | 11.1% | Z3 UNSAT (`0.00s`) & Thm. 2 | [`record_N3_k1.json`](results/record_N3_k1.json) | [`Verify_N3_k1.lean`](results/Verify_N3_k1.lean) | `1.46s` |
| **4** | 64 | **4** | **Exact** | 25.0% | Mod2D + Z3 UNSAT (`0.44s`) | [`record_N4_k4.json`](results/record_N4_k4.json) | [`Verify_N4_k4.lean`](results/Verify_N4_k4.lean) | `1.28s` |
| **5** | 125 | **7** | **Exact** | 28.0% | Mod1D + Z3 UNSAT (`0.30s`) | [`record_N5_k7.json`](results/record_N5_k7.json) | [`Verify_N5_k7.lean`](results/Verify_N5_k7.lean) | `1.31s` |
| **6** | 216 | **8** | **Exact** | 22.2% | Lifting (`0.08s`) + Thm. 2 | [`record_N6_k8.json`](results/record_N6_k8.json) | [`Verify_N6_k8.lean`](results/Verify_N6_k8.lean) | `1.34s` |
| **7** | 343 | **19+** | Lower Bound | 38.8% | Parallel Z3 5.5.0 (`1743.08s`) | [`record_N7_k19.json`](results/record_N7_k19.json) | [`Verify_N7_k19.lean`](results/Verify_N7_k19.lean) | `1.48s` |
| **8** | 512 | **26+** | Lower Bound | 40.6% | Modular + ILS (`0.64s`) | [`record_N8_k26.json`](results/record_N8_k26.json) | [`Verify_N8_k26.lean`](results/Verify_N8_k26.lean) | `1.51s` |
| **9** | 729 | **27** | **Exact** | 33.3% | Lifting (`0.11s`) + Thm. 2 | [`record_N9_k27.json`](results/record_N9_k27.json) | [`Verify_N9_k27.lean`](results/Verify_N9_k27.lean) | `1.72s` |
| **10** | 1000 | **52+** | Lower Bound | 52.0% | 8-Core Bitmask ILS (`60.66s`) | [`record_N10_k52.json`](results/record_N10_k52.json) | [`Verify_N10_k52.lean`](results/Verify_N10_k52.lean) | `24.76s` |

- **Theorem 2 Clique-Partition Upper Bound Certificate:** [`results/Verify_Theorem2_Div3.lean`](results/Verify_Theorem2_Div3.lean) (`exit_code = 0`, `1.76s`) — formally certifies the $27$-clique subgrids proving $\alpha(Q_3^3) \le 1$, $\alpha(Q_6^3) \le 8$, and $\alpha(Q_9^3) \le 27$.

---

## 2. One-Command Reproducibility

### Requirements
- Python 3.10+ with `z3-solver` (verified with **Z3 `5.5.0`**, package `z3-solver 5.5.0.0`), `matplotlib`, `numpy`
- [Lean 4](https://lean-lang.org/) (`elan`, verified with **Lean `v4.37.0`**) — **zero Mathlib dependency**

### Verify All 22 Lean 4 Formal Certificates (`exit_code = 0`)

**PowerShell (Windows):**
```powershell
Get-ChildItem results\Verify_*.lean | Sort-Object Name | ForEach-Object { lean $_.FullName; if ($LASTEXITCODE -ne 0) { throw "Failed: $($_.Name)" }; Write-Host "OK: $($_.Name)" }
```

**Bash (Linux / macOS / WSL):**
```bash
for f in results/Verify_*.lean; do lean "$f" && echo "OK: $f" || exit 1; done
```

### Run Discovery & Recompile Manuscript
```bash
# Run full hybrid discovery pipeline (N = 3..10)
python discovery_56h.py

# Run 8-core parallel bitmask ILS & B3 cube-and-conquer pass (N = 6, 9, 10)
python tighten_bounds.py

# Regenerate 300-DPI figures and compile LaTeX manuscript
python paper/generate_figures_v2.py
cd paper && tectonic paper_en.tex
```

---

## 3. Licensing & Copyright

- **Software & Lean 4 Certificates** (`discovery_56h.py`, `tighten_bounds.py`, `paper/generate_figures_v2.py`, `results/Verify_*.lean`): **MIT License** — see [`LICENSE`](LICENSE).
- **Scientific Manuscripts & Figures** (`paper/paper_en.tex`, `paper/Toroidal_3D_Queens_EN.pdf`, `paper/Toroidal_3D_Queens_TR.pdf`, `paper/figures_*/`): **Creative Commons Attribution 4.0 International (CC BY 4.0)** — see [`paper/LICENSE-CC-BY-4.0.txt`](paper/LICENSE-CC-BY-4.0.txt).

---

## 4. Citation

```bibtex
@software{adin_toroidal_3d_queens_2026,
  author       = {Ad{\i}n, Muhammed Yusuf},
  title        = {Formal Discovery of Independence Bounds for Toroidal 3D Queen Graphs via Hybrid Modular-SAT Search and Lean 4 Verification},
  year         = {2026},
  month        = dec,
  version      = {2.0.0},
  doi          = {10.5281/zenodo.25243997},
  license      = {MIT and CC-BY-4.0},
  url          = {https://doi.org/10.5281/zenodo.25243997}
}
```
