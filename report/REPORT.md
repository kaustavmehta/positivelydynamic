# Number formats for ML-potential molecular dynamics: posits, quires, floats, int8 and MX

*Emulation study: every arithmetic operation is rounded, scored against a locked float64 reference, with a synthesized hardware-cost proxy.*

Code, data and the one-command pipeline: repository `kaustavmehta/positivelydynamic`, branch `claude/number-formats-md`.
`./reproduce.sh` regenerates every number, table and figure in this report.

---

## 0. Summary

__SUMMARY__

---

## 1. Novelty check (Phase 0)

Full notes are in [`phase0_novelty.md`](phase0_novelty.md). Short version:

* **Closest prior work:** Portegies Zwart, *arXiv:2608.17032* (2026, accepted in CPC). It compares posit<16,1>/<32,2>/<64,3>
  with IEEE formats for **gravitational** N-body systems, using a 4th-order Hermite integrator (not symplectic) and the same
  two C++ posit libraries. Its conclusions: 16-bit formats are inadequate, and posit64 is about fp64 only with Universal.
  It has no short-range potentials, no symplectic integrator, no reversibility test, no ML potential, no isolation of the quire's
  effect, and no hardware cost.
* **Posits elsewhere:** weather and climate (Klöwer et al. 2020: posit16 beats fp16 in a shallow-water model) and HPC
  kernels (Posit-NPB; Mallasén et al.: posit64 with the quire). Posit DNNs: Deep Positron and Langroudi et al. (posit8 with exact MAC on small
  classifiers).
* **Low precision in MD:** Anton (fixed-point positions and forces, deterministic and bitwise reversible). OpenMM/AMBER mixed precision, Tinker-HP
  (64-bit integer force accumulation), MINT32 (2026; integer coordinates cut NVE drift 7-10x). MACE, DeePMD and NVIDIA work on
  FP32/TF32/BF16 MLIP inference.
* **Gap addressed here:**
  1. No posit or quire study in molecular dynamics with a symplectic integrator.
  2. No factorial separation of *position format x force format x accumulation*.
  3. No posit8 / MX / int8 comparison for an MLIP judged by NVE behaviour.
  4. No fidelity-vs-synthesized-cost Pareto analysis in an MD context.

## 2. Methods

### 2.1 Systems
| | Stage 1: Lennard-Jones argon | Stage 2: ML potential for copper |
|---|---|---|
| atoms | 256 (fcc 4x4x4 melted), ρ* = 0.8442, T* ≈ 0.72 | 108 (fcc 3x3x3 melted), a = 1.05 a₀ (EMT), T ≈ 1700 K |
| interaction | shifted-force LJ, r_c = 2.5σ (energy *and* force continuous) | radial Behler-Parrinello network: 16 Gaussian G2 descriptors (r_c = 5.2 Å), MLP 16-32-32-1 (tanh) |
| ground truth | float64 | MLIP evaluated in float64. Training data: ASE's built-in EMT potential for Cu (1200 labelled configurations, liquid 1400-2500 K and solid 300-1100 K, no downloads) |
| integrator | velocity Verlet, dt = 0.005 τ, NVE | velocity Verlet, dt = 2 fs, NVE |
| run length | 50 τ (10⁴ steps); long runs 250 τ | 10 ps (5000 steps); long runs 30 ps |

MLIP accuracy, from the float64 model on held-out EMT test configurations: **energy RMSE 0.29 meV/atom, force RMSE 0.027 eV/Å**
(2.8 % of the RMS force). Torch training, the locked numpy reference and the C++ engine agree to 8·10⁻¹⁵ eV/Å.
A radial-only descriptor is adequate because EMT, like EAM, is a density functional of pair distances.

### 2.2 Emulation
* **Library.** All non-native formats are emulated with **stillwater-sc/universal** (commit `19ba06a`):
  * `posit<32,2>`, `posit<16,2>`, `posit<16,1>`, `posit<8,{0,1,2}>`;
  * IEEE binary16 and bfloat16 as `cfloat<16,{5,8}>`, with subnormals;
  * OCP MX `mxint8` and `mxfp8` (E4M3, 32-element blocks, E8M0 scale);
  * the quire (posits: 16·n bits; cfloat/float: sized by `quire_traits`).

  float32 and float64 are native IEEE types, compiled with `-ffp-contract=off`.
* **Rounding after every operation.** Every `+ − × ÷` in the force pipeline is a Universal operator on format-typed values:
  geometry, cutoff test, descriptors, network forward *and* backward pass, and force assembly.
  Elementary functions (sqrt, exp, cos, sin, tanh) are evaluated in double on the exact operand and rounded once.
  This models a correctly rounded library, which is optimistic for real hardware.
* **The load/store trap, reproduced.** `*_storeonly` runs round only the inputs and the final forces, with double arithmetic
  in between. This is the commonly criticised shortcut, run here as a control.
* **Accumulation policies.**
  * *native*: s ← round(s + round(a·b)).
  * *quire*: exact sum of exact products, one rounding.
  * *fix64*: Anton-style 64-bit fixed point with a 2⁻³² grid. Associative and deterministic, but each term is rounded.
* **8-bit network mode (H3).** Geometry, descriptors and elementwise operations run in float32. The four matrix-vector products
  (W₁x, W₂h₁, W₂ᵀg₂, W₁ᵀg₁; the backward ones are needed for forces) use 8-bit operands:
  * **int8**: symmetric, per-output-channel weight scales, static per-tensor activation scales calibrated on 100 training
    configurations, int32 accumulation.
  * **MXINT8 / MXFP8**: dynamic block scales; native = Universal's FP32 block dot product.
  * **posit8 es0/1/2**: unscaled.
  * **posit8 + power-of-two scale**: same calibration information as int8, so posit tapering is separated from range placement.
  * **FP8 E4M3**: unscaled.
  * bf16/fp16/posit16 operands for comparison.

  "Exact" accumulation is a quire. For 8-bit operands a **128-bit Kulisch register** with LSB 2⁻⁴⁸ is exact for every posit8 (es ≤ 2)
  and E4M3 product. This is exactly the posit8 quire width of the 2022 standard. It is verified bitwise against Universal's
  `quire<float>` on 800 000 dot products, and the MX exact-on-codes path on 200 000 block dot products.
* **Positions and velocities.**
  * float64 or float32.
  * Fixed point, 32 or 64 bits: the box maps to 2^bits, so integer wrap-around is the periodic boundary and the
    minimum image comes for free.
  * Fixed-point increments use round-to-nearest-even, which is sign-symmetric, so the integrator is exactly reversible.
* **Determinism.**
  * Single-threaded, fixed seeds.
  * Pairs are visited in canonical (i, j) order, and the cutoff test is done in the compute format, so forces are a pure
    function of stored positions, independent of neighbour-list history.
  * Repeated runs are bitwise identical (sha256-checked).

### 2.3 Locked reference and metrics
`reference/` holds the float64 numpy LJ code, the EMT data generator, the float64 MLIP evaluator and `metrics.py`.
The files are read-only with a SHA-256 manifest, and `reproduce.sh` refuses to run if it is modified.
**Every trajectory is scored by the same float64 code**:
* the energy is the true float64 Hamiltonian of the *stored* state, not the low-precision energy;
* drift is the least-squares slope of E(t)/N;
* fluctuation is the residual standard deviation;
* instability is the first time with |ΔE|/N > 0.05 (ε or eV), or non-finite values / fixed-point overflow;
* RDF and diffusion (Einstein, multiple time origins) are compared against ±2σ of float64 replicas;
* reversibility is N steps forward, velocity reversal, N steps back, and the RMS distance from the start;
* force error is the relative RMSE against float64 forces on 20 snapshots.

### 2.4 Hardware cost proxy
Combinational units synthesized with **Yosys 0.33**, same script for every unit:
* generic 2-input gates mapped with ABC, reported as NAND2 equivalents with Nangate45-like weights;
* Xilinx 7-series LUTs (`synth_xilinx -nodsp`).

Sources:
* IEEE units: **Berkeley HardFloat Release 1 (Verilog)**, with one documented sticky-bit width patch needed for bf16/fp8.
* Posit units: **PACoGen** and a new in-house standard-conforming posit core.
* Quire MACs, Kulisch MACs, MX block dot products and int8/fixed units: new RTL.

Every synthesized unit is simulated against an exact reference in RTL *and* as a gate-level netlist: 59 units, all exhaustive or
about 10⁵ vectors. Details are in `hw/README.md`. **These are gate and LUT counts, a proxy for silicon cost: no place-and-route,
timing or power.**

## 3. Validating the emulation (before trusting any result)
* **Scalar arithmetic.** 7·10⁶ random +, −, ×, ÷, sqrt operations over fp16, bf16, posit<16,2>, <16,1>, <8,2>, <8,0>, <32,2>, checked
  against **SoftPosit**, numpy and ml_dtypes: **0 mismatches**. 14 000 quire dot products against SoftPosit quires and exact
  rationals: **0 mismatches** (`results/validation/fmt_check.txt`).
* **Value tables.** All 65 536 posit<16,2> and 256 posit<8,2> bit patterns match SoftPosit, and double→posit→double round-trips exactly.
* **MX.** MXFP8 matches Microsoft's `microxcaling` reference bit for bit. MXINT8 differs in 11 of 128 000 elements, all
  convention differences: ties-to-even (Universal, per OCP) vs half-away rounding, and use of the −128 code.
* **Independent implementations.** The C++ float64 LJ engine matches the independent numpy reference to 10⁻¹³. The float64 MLIP agrees across
  torch, numpy and C++ to 10⁻¹⁴.
* **Assembly and compiler audit** (`analysis/asm/FINDINGS.md`).
  * The emulated posit and cfloat arithmetic compiles to pure integer code: a posit16 multiply reaches 747 instructions, one
    `imul`, one `bsr`, and **zero floating-point instructions**.
  * The float kernels contain no FMA.
  * The results are **bitwise identical at -O0, -O2 and -O3 -march=native** with contraction disabled.
  * GCC's default `-ffp-contract=fast` silently inserts 46-75 FMAs and changes every float32 result. It also changes posit runs, but
    only through the float64 position integrator. With fixed-point positions, posit trajectories are invariant even under
    `-ffast-math`.
* **The trap matters.** Load/store-only rounding understates the force error by 1.7-1.8x for fp16, bf16 and posit16
  (Fig. 4 ◆), and lets bf16 run 3.4x longer before its energy runs away (49.9 τ vs 14.7 τ).

__RESULTS__

## 7. Limitations
* **Emulation.**
  * Elementary functions are modelled as correctly rounded, which is optimistic for sqrt/exp/tanh hardware in 16/8-bit formats.
  * Constants (σ, ε, cutoffs, network weights) are rounded once into each format; no format-aware re-scaling of units was attempted.
    Posits, whose accuracy peaks at magnitude 1, benefit from reduced LJ units; the MLIP's Å/eV units were not tuned.
  * Universal's posit<8,1> has no independent cross-check: SoftPosit lacks it, so only es0/es2 were checked.
  * `fix64` accumulation and quire gave bitwise-identical trajectories for 16-bit forces, so they cannot be told apart here.
* **System size and statistics.**
  * 256 and 108 atoms, 50 τ / 10 ps (long runs 250 τ / 30 ps).
  * Drift slopes below about 5·10⁻⁷ ε/atom/τ (LJ) are inside the float64 replica band and not resolvable.
  * Diffusion coefficients have about 8 % (LJ) and about 10 % (MLIP) replica scatter, so only gross observable errors would be visible.
  * Replicas use 3-4 independent initial states. Larger effects are robust; small factor-of-two differences are not.
* **MLIP.** One small radial architecture and post-training quantization only (no quantization-aware training, no equivariant
  model). The int8 scheme benefits from calibration data that posit8 does not need; the scaled-posit8 variant was added to control for that.
* **Hardware proxy.**
  * Combinational, area-oriented ABC, default ripple-carry adders and array multipliers, generic gate weights, no place-and-route, timing or
    power. Ratios between units built the same way are more meaningful than absolute counts, and even ratios can move by tens
    of percent with other adder/multiplier architectures.
  * PACoGen's posit cores were **not** standard-conforming: add mismatches of 2.6-4.7 %, posit8 multiply 9.2 %. The Pareto analysis
    therefore uses the in-house verified posit core, which is 5-10 % larger.
  * The MX per-element cost is block cost divided by 32.
  * The position/velocity integrator (fixed-point adders, about 230 NAND2-eq for 32 bits) is not included in the MAC cost.
