# Independence Numbers and Bounds for Three-Dimensional Toroidal Queen Graphs ($Q_N^3$) for $3 \le N \le 10$

[![Concept DOI](https://img.shields.io/badge/Zenodo%20Concept%20DOI-10.5281%2Fzenodo.25243997-blue.svg)](https://doi.org/10.5281/zenodo.25243997)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)
[![Paper License: CC BY 4.0](https://img.shields.io/badge/Paper%20License-CC%20BY%204.0-lightgrey.svg)](paper/LICENSE-CC-BY-4.0.txt)
[![Lean 4](https://img.shields.io/badge/Verified%20with-Lean%204.37.0%20(22%2F22)-brightgreen.svg)](results/)
[![Solver: Z3](https://img.shields.io/badge/Solver-Z3%205.5.0-orange.svg)](discovery_56h.py)

**Author:** Muhammed Yusuf Adın (`© 2026 Muhammed Yusuf Adın` · ORCID: [`0009-0008-2758-1788`](https://orcid.org/0009-0008-2758-1788))

This repository contains the search algorithms, explicit independent-set witnesses, standalone cross-checks, and **Lean 4 (v4.37.0)** kernel-reduction certificates for the three-dimensional toroidal queen graph $Q_N^3 = ((\mathbb{Z}/N\mathbb{Z})^3, E)$ across $3 \le N \le 10$ (the smallest orders satisfying $\gcd(N, 210) > 1$).

### Scientific Manuscripts & Provenance (`© 2026 Muhammed Yusuf Adın` — CC BY 4.0)
- **English Journal Manuscript (`article` class, MSC 2020 `05C69, 05C35`):** [`paper/Toroidal_3D_Queens_EN.pdf`](paper/Toroidal_3D_Queens_EN.pdf) (LaTeX source: [`paper/paper_en.tex`](paper/paper_en.tex))
- **Turkish Journal Manuscript (`article` class, MSC 2020 `05C69, 05C35`):** [`paper/Toroidal_3D_Queens_TR.pdf`](paper/Toroidal_3D_Queens_TR.pdf) (LaTeX source: [`paper/paper_tr.tex`](paper/paper_tr.tex))
- **DergiPark / TR Dizin Bilingual-Header Full-Text Manuscript:** [`paper/Toroidal_3D_Queens_DergiPark.pdf`](paper/Toroidal_3D_Queens_DergiPark.pdf) (LaTeX source: [`paper/paper_dergipark.tex`](paper/paper_dergipark.tex); submission metadata: [`paper/DergiPark_Ust_Veri_Formu.txt`](paper/DergiPark_Ust_Veri_Formu.txt))
- **Cryptographic Integrity Manifest (SHA-256):** [`CHECKSUMS.sha256`](CHECKSUMS.sha256)

---

## 1. Summary of Computed Values and Bounds ($3 \le N \le 10$)

Combining the $27$-clique partition bound $\alpha(Q_{3m}^3) \le m^3$ (**Theorem 2**), the layer-slice bound $\alpha(Q_N^3) \le N\alpha(Q_N^2)$ (**Proposition 2**, using OEIS A085801), bitmask iterated local search, and translation + octahedral $B_3$ canonical-cone symmetry breaking in Z3 (`v5.5.0`):

| Order ($N$) | $N^3$ | Lower Bound | Algebraic Upper Bound | Value / Range | $k / N^2$ | Search / Bound Source | Witness JSON | Lean 4 Certificate (`exit_code = 0`) | Lean Time |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :---: |
| **3** | 27 | **1** | 1 (Thm. 2) | **1** | 11.1% | Z3 UNSAT (`0.00s`), Thm. 2 | [`record_N3_k1.json`](results/record_N3_k1.json) | [`Verify_N3_k1.lean`](results/Verify_N3_k1.lean) | `1.46s` |
| **4** | 64 | **4** | 8 (Prop. 2) | **4**\* | 25.0% | Mod2D + Z3/B&B UNSAT (`0.44s`) | [`record_N4_k4.json`](results/record_N4_k4.json) | [`Verify_N4_k4.lean`](results/Verify_N4_k4.lean) | `1.28s` |
| **5** | 125 | **7** | 24 (Williams) / 25 | **7**\* | 28.0% | Mod1D + Z3/B&B UNSAT (`0.30s`) | [`record_N5_k7.json`](results/record_N5_k7.json) | [`Verify_N5_k7.lean`](results/Verify_N5_k7.lean) | `1.31s` |
| **6** | 216 | **8** | 8 (Thm. 2) | **8** | 22.2% | Lifting (`0.08s`) + Thm. 2 | [`record_N6_k8.json`](results/record_N6_k8.json) | [`Verify_N6_k8.lean`](results/Verify_N6_k8.lean) | `1.34s` |
| **7** | 343 | **19** | 49 (Prop. 1, 2)\*\* | **$[19, 49]$** | 38.8% | Parallel Z3 5.5.0 (`1743.08s`) | [`record_N7_k19.json`](results/record_N7_k19.json) | [`Verify_N7_k19.lean`](results/Verify_N7_k19.lean) | `1.48s` |
| **8** | 512 | **26** | 48 (Prop. 2)\*\* | **$[26, 48]$** | 40.6% | Modular + ILS (`0.64s`) | [`record_N8_k26.json`](results/record_N8_k26.json) | [`Verify_N8_k26.lean`](results/Verify_N8_k26.lean) | `1.51s` |
| **9** | 729 | **27** | 27 (Thm. 2) | **27** | 33.3% | Lifting (`0.11s`) + Thm. 2 | [`record_N9_k27.json`](results/record_N9_k27.json) | [`Verify_N9_k27.lean`](results/Verify_N9_k27.lean) | `1.72s` |
| **10** | 1000 | **52** | 90 (Prop. 2)\*\* | **$[52, 90]$** | 52.0% | 8-Core Bitmask ILS (`60.66s`) | [`record_N10_k52.json`](results/record_N10_k52.json) | [`Verify_N10_k52.lean`](results/Verify_N10_k52.lean) | `24.76s` |

- **Verification Scope in Lean 4:** All 21 lower-bound witness files (`results/Verify_N*_k*.lean`) and [`results/Verify_Theorem2_Div3.lean`](results/Verify_Theorem2_Div3.lean) (checking the $27$-clique property of $G_{0,0,0}$ for $m \in \{1, 2, 3\}$ in `1.76s`) compile under **Lean v4.37.0** via kernel reduction (`by decide`, zero Mathlib imports, zero `sorry`, zero `native_decide`; `#print axioms` reports `'...' does not depend on any axioms` for every theorem).
- \*The upper bounds $\alpha(Q_4^3) \le 4$ and $\alpha(Q_5^3) \le 7$ rely on Z3 UNSAT refutations corroborated independently by the solver-free branch-and-bound script [`verify_bounds_and_lp.py`](verify_bounds_and_lp.py) (`431` nodes / `0.003s` for $N=4$; `51,449` nodes / `0.038s` for $N=5$); these UNSAT results are not certified in Lean 4.
- \*\*Translation-averaged Fourier linear programming (`verify_bounds_and_lp.py`) further tightens the numerical LP upper bounds to $24.5 \Rightarrow 24$ ($N=7$), $32$ ($N=8$), and $80$ ($N=10$).

---

## 2. Reproducibility

### Requirements
- Python 3.10+ (`z3-solver 5.5.0.0`, `numpy`, `scipy`, `matplotlib`)
- [Lean 4](https://lean-lang.org/) (`v4.37.0`, zero Mathlib dependency)

### Verify All 22 Lean 4 Certificates (`exit_code = 0`)

**PowerShell (Windows):**
```powershell
Get-ChildItem results\Verify_*.lean | Sort-Object Name | ForEach-Object { lean $_.FullName; if ($LASTEXITCODE -ne 0) { throw "Failed: $($_.Name)" }; Write-Host "OK: $($_.Name)" }
```

**Bash (Linux / macOS / WSL):**
```bash
for f in results/Verify_*.lean; do lean "$f" && echo "OK: $f" || exit 1; done
```

### Run Standalone Cross-Checks, Search, and Manuscript Build
```bash
# Run zero-Z3 exact backtracking (N = 3, 4, 5) and Fourier LP upper bounds (N = 3..10)
python verify_bounds_and_lp.py

# Run search scripts
python discovery_56h.py
python tighten_bounds.py

# Regenerate 300-DPI figures and compile LaTeX manuscripts
python paper/generate_figures_v2.py
python paper/generate_figures_tr_v2.py
cd paper && tectonic paper_en.tex && tectonic paper_tr.tex
```

---

## 3. Dual Licensing & Copyright

All original works in this repository are copyright **`© 2026 Muhammed Yusuf Adın`**:
- **Software & Lean 4 Formal Certificates** (`discovery_56h.py`, `tighten_bounds.py`, `verify_bounds_and_lp.py`, `paper/generate_figures_*.py`, `results/Verify_*.lean`): **MIT License** — see [`LICENSE`](LICENSE).
- **Scientific Manuscripts & Figures** (`paper/paper_en.tex`, `paper/paper_tr.tex`, `paper/Toroidal_3D_Queens_EN.pdf`, `paper/Toroidal_3D_Queens_TR.pdf`, `paper/figures_*/`): **Creative Commons Attribution 4.0 International (CC BY 4.0)** — see [`paper/LICENSE-CC-BY-4.0.txt`](paper/LICENSE-CC-BY-4.0.txt).

---

## 4. Citation

```bibtex
@software{adin_toroidal_3d_queens_2026,
  author       = {Ad{\i}n, Muhammed Yusuf},
  title        = {Independence Numbers and Bounds for Three-Dimensional Toroidal Queen Graphs ($Q_N^3$) for $3 \le N \le 10$},
  year         = {2026},
  month        = dec,
  version      = {2.1.0},
  doi          = {10.5281/zenodo.25243997},
  license      = {MIT and CC-BY-4.0},
  url          = {https://doi.org/10.5281/zenodo.25243997}
}
```
