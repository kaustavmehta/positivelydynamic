# Number formats for ML-potential molecular dynamics: posits, quires, floats, int8 and MX

*Emulation study: every arithmetic operation is rounded, scored against a locked float64 reference, with a synthesized hardware-cost proxy.*

Code, data and the one-command pipeline: repository `kaustavmehta/positivelydynamic`, branch `claude/number-formats-md`.
`./reproduce.sh` regenerates every number, table and figure in this report.

---

## 0. Summary

**Question.** Which number format gives the best physical fidelity per bit of hardware in MD driven by a machine-learned potential?
I compared posits (with and without quire), IEEE float32/16, bfloat16, int8, FP8 and OCP MX formats. Two systems were used: Lennard-Jones argon,
and a Behler-Parrinello MLIP trained on ASE's EMT copper. Every operation was rounded through a validated emulator, every
trajectory was scored by a locked float64 reference, and cost came from Yosys-synthesized, simulation-verified arithmetic units.

**Main findings**
1. **Per bit, posits are the most accurate format for computing forces.** posit16 es1 forces have 3-3.5x lower error than
   float16 and about 25x lower than bfloat16. posit32 has 15x lower error than float32. The ranking is identical in LJ and in the MLIP (Fig. 4).
2. **No 16-bit format conserves energy like float32. The failure mode is an energy random walk, not a drift.** With 16-bit forces
   the total energy diffuses (ΔE_rms ∝ t^0.35-0.5). Its diffusion coefficient D_E is 3x (posit16 es1) to 35x (float16)
   above the float32 level in LJ, and 6-35x in the MLIP; float32 and posit32 sit on the float64 integrator floor (Figs. 11, 12, 3).
   bfloat16 heats systematically, and posit8 forces blow up within 20-60 steps. D_E is introduced here as the right
   fidelity metric: replica scatter is within 1.5x, against 4-50x for drift slopes.
3. **H1 rejected.** Fixed-point positions + posit16 forces + quire: D_E is 8x (es2) or 3x (es1) float32's, and fluctuation 2-4x.
   Over 250 τ (5·10⁴ steps) the float32 energy stays bounded (max |ΔE|/N = 4.7·10⁻⁴ ε). fixed64 + posit16 es2 + quire wanders to 5.6·10⁻³ (12x), and posit16 es1 + quire to 2.4·10⁻³ (5x); see Fig. 8.
4. **H2 rejected.** Changing the force format moves D_E 8.5x across the 16-bit formats. Exact accumulation (quire) lowers
   it by only 1.4-1.6x in LJ (statistically resolved with 4 independent starts each), and makes no measurable difference in the whole-pipeline MLIP.
   About 96 % of the 16-bit MLIP force error comes from geometry, descriptors and elementwise functions, not from sums. *Inside* the
   network's 32-term dot products, though, exact accumulation cuts force error 3.5x, and it is what keeps 8-bit posit networks stable at all.
5. **H3 rejected for force error, mixed for stability.** Calibrated int8 has the lowest 8-bit force error (1.8 %); the best posit8
   variant (es1 with a power-of-two scale) has 2.3 %. In NVE, the best posit8 (scaled es1 + quire) and MXINT8 tie for the lowest
   energy diffusion, 2x below static-scale int8. Unscaled posit8 is 2-4x worse than int8. All 8-bit networks share the
   hole failure of item 10 at the same rate (int8 = MXINT8). With native (posit8-rounded) accumulation, five of the six posit8
   variants and unscaled FP8 go unstable within 8 ps; posit8 es0 fails at once. A posit8 quire MAC costs 3.7x an MXINT8 element-MAC, which delivers
   the same energy behaviour.
6. **Fixed-point positions give bitwise time reversibility for every force format**: 40 runs, posit, float or 8-bit network forces.
   Quantized forces also *delay* the chaotic amplification of round-off with float64 positions, because a rounded force is
   piecewise constant in position.
7. **Observables are robust while the trajectory stays physical.** RDF and diffusion coefficients are within float64 replica scatter for
   every configuration that neither crossed the energy threshold nor fused atoms (item 10). Energy conservation is far more sensitive than
   structure or diffusion.
8. **Hardware (proxy):**
   * a posit16 MAC costs 1.5x a float16 MAC and half a float32 MAC;
   * a float16 Kulisch exact-accumulate MAC is *cheaper* than a rounded float16 MAC;
   * the posit16 quire MAC costs 1.6x the posit16 MAC;
   * the LJ force-fidelity Pareto front runs float16+Kulisch → posit16 es1 → float32 → posit32 (Fig. 9).
9. **Methodology traps, quantified.**
   * Rounding only at load/store understates force error 1.7-1.8x and makes bfloat16 look 3.4x more stable.
   * GCC's default FMA contraction silently changes float results (posit emulation is immune).
   * The open-source PACoGen posit cores are not 2022-standard conforming: 2.6-9 % mismatches.

10. **The failure that energy checks miss: the MLIP's hole.** The float64 MLIP has no repulsive core. Pushing an atom towards a
    neighbour costs 1.8 eV up to r ≈ 1.8 Å, and the energy then falls back to about 0 below 1.6 Å. Trajectories that cross this barrier
    *fuse* two atoms (pair distance < 0.2 Å). The float64 energy does not register it, because the reference model itself has the hole.
    * 12 low-precision trajectories fused; 8 of them had passed every energy check.
    * A dedicated 60 x 10 ps probe per scheme measures **1.7 fusions/ns for float64 itself** against **8.6/ns for int8 and 8.7/ns for MXINT8**
      networks. That is about 5x, but only suggestive with these counts (p = 0.07).
    * For MLIP-MD precision studies this is the practical lesson: **check structure (minimum pair distance), not only energy.** And
      quantization noise raises the rate at which a trajectory finds a model's extrapolation holes.

**Recommendation.** For a fixed 16-bit budget, posit16 es1 is the most accurate force format; float16 with a Kulisch accumulator is the
cheapest. Neither is adequate for long energy-conserving NVE MLIP-MD: use float32 (or posit32) force evaluation, which is on the Pareto front.
Store positions and velocities in 64-bit fixed point, which costs nothing and buys determinism and exact reversibility. For 8-bit network
inference, MXINT8 is the best point found: cheapest unit, best energy behaviour, and the same hole-finding rate as int8. Posit8 is viable
only with scaling *and* a quire, and then costs more for no gain. Whatever the format, an MLIP for low-precision MD needs a repulsive prior
(e.g. ZBL) or training data that covers short distances.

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
* instability is the first time with |ΔE|/N > 0.05 (ε or eV), or non-finite values / fixed-point overflow. For the MLIP, also the
  first frame with a pair closer than 1.5 Å ("atom fusion"). This criterion was added after the main analysis; see 5.3;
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

## 4. Stage 1: Lennard-Jones argon

### 4.1 Force error by format (Fig. 4 left; `tables/lj_force_rmse.md`)
Relative force RMSE against float64 on 20 liquid snapshots, float64 positions:

| force format | native | quire | fix64 acc | load/store-only |
|---|---|---|---|---|
| posit32 es2 | 4.6·10⁻⁸ | 4.3·10⁻⁸ | 4.3·10⁻⁸ | |
| float32 | 6.8·10⁻⁷ | 6.6·10⁻⁷ | 6.6·10⁻⁷ | |
| posit16 es1 | 1.9·10⁻³ | 1.6·10⁻³ | 1.6·10⁻³ | |
| posit16 es2 | 2.9·10⁻³ | 2.8·10⁻³ | 2.8·10⁻³ | 1.6·10⁻³ |
| float16 | 5.7·10⁻³ | 5.6·10⁻³ | 5.6·10⁻³ | 3.2·10⁻³ |
| bfloat16 | 4.4·10⁻² | 4.3·10⁻² | 4.3·10⁻² | 2.5·10⁻² |
| posit8 es0/1/2 | 0.70 / 0.37 / 0.80 | 0.68 / 0.36 / 0.79 | | 0.43 (es2) |

![Fig. 4: Relative force error vs float64 by format and accumulation. Left: LJ (◆ = load/store-only rounding). Right: Cu MLIP with the whole pipeline in the format; the line marks the float64 model's own error vs EMT.](figures/fig4_force_error.png)
*Fig. 4: Relative force error vs float64 by format and accumulation. Left: LJ (◆ = load/store-only rounding). Right: Cu MLIP with the whole pipeline in the format; the line marks the float64 model's own error vs EMT.*

* At equal width, **posits beat IEEE floats on accuracy**:
  * posit32 forces are 15x more accurate than float32;
  * posit16 es1 is 3.5x more accurate than float16, and posit16 es2 2x;
  * posit16 es1 is 27x more accurate than bfloat16.

  This is the tapered-precision advantage seen by Klöwer et al. in weather models, carried over to MD. LJ in reduced units keeps the
  quantities near 1, where posits have their extra bits.
* The quire barely changes the force error (≤ 15 %). Most of the error is made *before* accumulation: in r², 1/r⁶ and the force
  prefactor, each rounded in the format. Pair sums are short (about 40 terms per atom).
* 8 bits cannot represent LJ forces. Every posit8 variant has 37-80 % error.

![Fig. 1: LJ total energy vs time for representative force formats (float64 positions). Right panel: zoom.](figures/fig1_lj_energy_traces.png)
*Fig. 1: LJ total energy vs time for representative force formats (float64 positions). Right panel: zoom.*

![Fig. 2: |drift| for the full position x force x accumulation grid (one seed; see Fig. 11 for replica statistics).](figures/fig2_lj_drift_heatmap.png)
*Fig. 2: |drift| for the full position x force x accumulation grid (one seed; see Fig. 11 for replica statistics).*

### 4.2 Stability and energy conservation (Figs. 1, 2, 11, 12; `tables/lj_drift_grid.md`, `tables/lj_replicas.md`)
* **posit8, any es:** the energy runs away within 0.1-0.3 τ (20-60 steps). **bfloat16:** heats steadily and crosses the
  0.05 ε/atom instability threshold at 11-25 τ, depending on positions and accumulation. Every float16 and posit16 run is stable for 50 τ.
* **float32 throughout is indistinguishable from float64.** Over 4 independent initial states: |drift| geometric mean 3.8·10⁻⁷ vs
  2.9·10⁻⁷ ε/atom/τ, fluctuation 1.16·10⁻⁴ vs 1.17·10⁻⁴. Both values are integrator-dominated, the bounded shadow-Hamiltonian
  oscillation of velocity Verlet at dt = 0.005.
* **16-bit forces make the energy random-walk.** The RMS energy change grows as lag^α with α = 0.34-0.47, compared with α ≈ 0.01 for
  float32/64 (Fig. 12). Rounding errors in the forces act as a weak stochastic force that breaks symplecticity. The energy diffuses
  rather than drifting linearly, so a drift slope is a noisy statistic: replica ranges span a factor 4-50. The **energy-diffusion coefficient D_E =
  ⟨ΔE²⟩/2t** is a far tighter fidelity metric, with replica ranges within a factor of 1.5:

| forces (float64 positions) | accumulation | D_E (ε²/atom²/τ), geo-mean of 4 seeds | range | fluctuation (ε/atom) |
|---|---|---|---|---|
| float64 / float32 (float32 positions) | native | 4.6·10⁻⁹ / 4.4·10⁻⁹ (integrator floor) | | 1.17·10⁻⁴ / 1.16·10⁻⁴ |
| float16 | native | 1.6·10⁻⁷ | 1.2-2.6·10⁻⁷ | 9.6·10⁻⁴ |
| float16 | quire | 1.2·10⁻⁷ | 1.1-1.5·10⁻⁷ | 8.2·10⁻⁴ |
| posit16 es2 | native | 6.0·10⁻⁸ | 3.4-8.4·10⁻⁸ | 5.9·10⁻⁴ |
| posit16 es2 | quire | 3.7·10⁻⁸ | 3.1-4.7·10⁻⁸ | 4.9·10⁻⁴ |
| posit16 es1 | native | 2.2·10⁻⁸ | 1.8-3.3·10⁻⁸ | 3.6·10⁻⁴ |
| posit16 es1 | quire | 1.4·10⁻⁸ | 1.1-1.7·10⁻⁸ | 2.6·10⁻⁴ |

![Fig. 11: LJ drift, fluctuation and energy-diffusion coefficient over 4 independent initial states (bars = geometric mean). Hollow = native sum, filled = quire.](figures/fig11_lj_replicas_h1h2.png)
*Fig. 11: LJ drift, fluctuation and energy-diffusion coefficient over 4 independent initial states (bars = geometric mean). Hollow = native sum, filled = quire.*

![Fig. 12: RMS energy change vs lag. float32/64 stay flat (bounded shadow-Hamiltonian oscillation); 16-bit forces make the energy random-walk (slope α ≈ 0.3-0.6).](figures/fig12_energy_walk.png)
*Fig. 12: RMS energy change vs lag. float32/64 stay flat (bounded shadow-Hamiltonian oscillation); 16-bit forces make the energy random-walk (slope α ≈ 0.3-0.6).*

* **Position format barely matters once forces are 16-bit.**
  * fixed64 positions give results identical to float64.
  * fixed32 and float32 positions add nothing visible on top of 16-bit force noise (Fig. 2).
  * With float64 or float32 forces, float32/fixed32 positions are also inside the reference band over 50 τ. At this system size and
    run length, MINT32's position-precision effect is below our noise floor.
* **Force quantization suppresses chaotic amplification of tiny perturbations.** With posit16 forces, float64-position and
  fixed64-position trajectories stay within 10⁻¹² σ over all 10⁴ steps, despite starting 10⁻¹⁹ apart and a Lyapunov time of
  about 1 τ. Fixed32 positions (10⁻⁹ apart) decorrelate within 10 τ. A rounded force is piecewise constant in the positions:
  perturbations below the rounding granularity never change it, until one crosses a rounding boundary.

* **Long runs (250 τ, Fig. 8):**
  * float32/float64 energy excursions stay below 5·10⁻⁴ ε/atom, and their apparent D_E falls as the window grows (1·10⁻⁹ at 250 τ vs 4.6·10⁻⁹ at 50 τ),
    as a bounded oscillation must.
  * The 16-bit D_E values are unchanged between 50 τ and 250 τ (posit16 es2 + quire: 3.7 → 3.9·10⁻⁸): genuine diffusion.
  * Energy excursions reached 2.4·10⁻³ (posit16 es1 + quire), 5.6·10⁻³ (posit16 es2 + quire), 1.1·10⁻² (posit16 es2 native) and
    2.3·10⁻² ε/atom (float16 + quire).
  * D and RDF stayed within the reference band even then (−3.4 % to +2.7 %).

![Fig. 8: Long runs. Left: LJ, 250 τ. Right: Cu MLIP, 30 ps.](figures/fig8_long_runs.png)
*Fig. 8: Long runs. Left: LJ, 250 τ. Right: Cu MLIP, 30 ps.*

### 4.3 Time reversibility (Fig. 5; `tables/reversibility.md`)
* **Fixed-point positions and velocities are bitwise reversible for every force format:** all 28 runs at N = 100 and 1000,
  plus N = 3000 and 10 000 for posit16 forces with fixed64 positions. This holds because forces are deterministic functions of positions and the increments are rounded
  symmetrically. The force *format* is irrelevant to reversibility. This is the Anton property, and it holds with posit or float forces equally.
* **Float32 positions** lose reversibility quickly: 10⁻⁶ σ after 100 steps, order σ (fully decorrelated) after 1000.
* **Float64 positions:** with float64 forces the round-trip error grows chaotically, 2·10⁻¹⁵ at N=100 to 2·10⁻⁸ at 1000
  to σ by 3000. With *quantized* forces the error stays at round-off level far longer, and longer the coarser the quantization:
  float32 forces 2·10⁻¹⁴ at N = 3000 but diverged (2.7 σ) at N = 10 000; bfloat16 and posit16 forces still 1·10⁻¹³ at N = 10 000.
  This is the piecewise-constant mechanism above. It is a property of the dynamics' sensitivity, not an accuracy advantage:
  the quantized trajectory is reversible, but it is a trajectory of a different, noisy force field.

![Fig. 5: Round-trip error after N steps forward and N back. All fixed-point runs return bitwise to the start (plotted at the 10⁻²⁰ floor).](figures/fig5_reversibility.png)
*Fig. 5: Round-trip error after N steps forward and N back. All fixed-point runs return bitwise to the start (plotted at the 10⁻²⁰ floor).*

### 4.4 Observables (Fig. 6; `tables/lj_all_runs.md`)
* All 56 stable seed-1 configurations have diffusion coefficients within ±14 % (−13.4 % to +12.9 %) of the float64 mean. The float64 replicas themselves spread ±16 % (2σ).
  RDF deviations (RMS over r) are 0.006-0.012, the same as the replica-to-replica spread of 0.006-0.010.
* **At these system sizes and run lengths, no 16-bit or wider format produced a detectable structural or dynamical bias.** The degradation
  shows only in energy conservation, which is the more sensitive test.

![Fig. 6: Left: LJ radial distribution functions. Middle/right: diffusion-coefficient deviation from the float64 mean; grey = ±2σ of float64 replicas.](figures/fig6_observables.png)
*Fig. 6: Left: LJ radial distribution functions. Middle/right: diffusion-coefficient deviation from the float64 mean; grey = ±2σ of float64 replicas.*

## 5. Stage 2: ML potential for copper (EMT-trained Behler-Parrinello network)

### 5.1 Whole pipeline in one format (Figs. 3 right, 4 right; `tables/mlip_force_rmse.md`, `tables/mlip_full_DE.md`)
Force error relative to the float64 MLIP on 20 liquid snapshots. For scale, the float64 model's own error against EMT is 2.7 %:

| format | native | quire | fix64 acc |
|---|---|---|---|
| posit32 es2 | 5.4·10⁻⁸ | 5.2·10⁻⁸ | 5.2·10⁻⁸ |
| float32 | 8.0·10⁻⁷ | 7.6·10⁻⁷ | 7.6·10⁻⁷ |
| posit16 es1 | 2.3·10⁻³ | 2.2·10⁻³ | 2.2·10⁻³ |
| posit16 es2 | 4.4·10⁻³ | 4.1·10⁻³ | 4.1·10⁻³ |
| float16 | 7.7·10⁻³ | 7.4·10⁻³ | 7.4·10⁻³ |
| bfloat16 | 5.4·10⁻² | 5.3·10⁻² | 5.3·10⁻² |

* The ranking is the same as for LJ. posit16 es1 has 3.4x less force error than float16 and 24x less than bfloat16; posit32 has 15x less than float32.
  All 16-bit formats except bfloat16 stay below the model's own error. bfloat16, at 5 %, exceeds it.
* The quire again changes the force error by only about 5 %. **Where the error comes from:** with *only the network* in posit16 (descriptors
  float32), the force error is 1.6·10⁻⁴ with exact accumulation, against 4.1·10⁻³ for the whole pipeline in posit16. So about 96 % of
  the 16-bit error is made in geometry, Gaussian descriptors (exp, cos) and elementwise operations, not in the long reductions.
  *Inside* the network the quire matters: posit16 network operands give 5.6·10⁻⁴ with native accumulation and 1.6·10⁻⁴ exact (3.5x).
  The same holds for float16 (9.3·10⁻⁴ vs 3.0·10⁻⁴) and bfloat16 (7.2·10⁻³ vs 2.3·10⁻³).
* **Energy conservation.**
  * float32 and posit32 are indistinguishable from float64: D_E ≈ 8·10⁻¹⁰ eV²/atom²/ps, the integrator floor.
  * 16-bit pipelines random-walk (geometric means over 4 runs): D_E posit16 es1 ≈ 5-6·10⁻⁹, posit16 es2 ≈ 8·10⁻⁹, float16 ≈ 3·10⁻⁸,
    i.e. 6x, 9x and 35x the float32 level.
  * bfloat16 heats systematically: drift 2·10⁻³ eV/atom/ps, D_E ≈ 4·10⁻⁶. The native-accumulation run fell into the MLIP hole at 7 ps
    (Section 5.3).
  * **Quire vs native over replicas** (seed + 3 perturbed 5 ps starts each, Fig. 3 right): float16 3.1·10⁻⁸ vs 3.0·10⁻⁸ (native vs quire),
    posit16 es2 7.7·10⁻⁹ vs 7.8·10⁻⁹, posit16 es1 6.3·10⁻⁹ vs 5.3·10⁻⁹. Within the replica ranges the quire has **no measurable effect** on
    whole-pipeline energy diffusion, while the format moves it 6x (float16 → posit16 es1). This is consistent with the error budget above:
    the sums are not where the 16-bit error is made.
* Diffusion coefficients for all stable whole-pipeline runs lie within −17 % to +19 % of the float64 mean (replica 2σ = ±12 %).
  posit16 es2 + quire (+19 %) and posit16 es1 native (−17 %) are just outside the band in single runs, which is not significant given
  the scatter of the replicas themselves.

![Fig. 3: Accumulation vs force format. Left: LJ |drift| (one seed) with native, quire and fixed64 accumulation. Right: Cu MLIP whole-pipeline energy-diffusion coefficient over replicas.](figures/fig3_h2_accumulation_vs_format.png)
*Fig. 3: Accumulation vs force format. Left: LJ |drift| (one seed) with native, quire and fixed64 accumulation. Right: Cu MLIP whole-pipeline energy-diffusion coefficient over replicas.*

### 5.2 The network at 8 bits (H3; Fig. 7; `tables/mlip_8bit.md`)
Geometry and descriptors in float32; the four matrix-vector products with 8-bit operands. Force error is on 20 liquid
snapshots, and D_E is the geometric mean over 5 runs (seed + 4 perturbed starts) unless noted:

| network operands | accumulation | rel. force RMSE | D_E (eV²/atom²/ps), before any failure | energy-unstable / fused (runs) |
|---|---|---|---|---|
| float32 (reference) | – | 8·10⁻⁷ | 8·10⁻¹⁰ (n=1) | 0 / 0 of 1 |
| float16 / posit16 es2 / bfloat16 | native | 9.3·10⁻⁴ / 5.6·10⁻⁴ / 7.2·10⁻³ | 1.2·10⁻⁹ / 1.4·10⁻⁹ (n=1) / 4.8·10⁻⁸ | 0 / 0 (of 5, 1, 5) |
| float16 / posit16 es2 / bfloat16 | exact | 3.0·10⁻⁴ / 1.6·10⁻⁴ / 2.3·10⁻³ | 1.2·10⁻⁹ / 9·10⁻¹⁰ / 4.8·10⁻⁹ (n=1 each) | float16: fused at 5.7 ps (1 of 1) |
| **int8** (per-channel W, static calibrated activations) | int32 (exact) | **1.83·10⁻²** | 3.3·10⁻⁷ (2.8-4.1) | 0 / 0 of 5 (+ long: 0) |
| **MXINT8** | exact (= native) | 2.44·10⁻² | **1.8·10⁻⁷** (1.2-2.6) | 0 / 2 of 5 (+ long: fused at 28 ps) |
| MXFP8 E4M3 | exact | 4.83·10⁻² | 2.0·10⁻⁶ | 0 / 0 of 5 |
| FP8 E4M3, unscaled | exact / native | 4.1·10⁻² / 1.0·10⁻¹ | 1.0·10⁻⁶ / – | exact 0 / 0 of 5; native energy 5.2 ps |
| posit8 es0 | exact / native | 1.75·10⁻¹ / 1.5 | – | energy 5.8 ps / fused 0.16 ps |
| posit8 es1 | exact / native | 3.57·10⁻² / 1.3·10⁻¹ | 6.9·10⁻⁷ / – | exact 0 / 1 of 5; native energy 3.7 ps |
| posit8 es2 | exact / native | 4.38·10⁻² / 1.1·10⁻¹ | 1.2·10⁻⁶ / – | exact 0 / 0 of 5; native energy 5.7 ps |
| **posit8 es1 + pow2 scale** | exact / native | **2.28·10⁻²** / 6.6·10⁻² | **1.5·10⁻⁷** (1.2-2.0) / 1.1·10⁻⁵ | exact 0 / 1 of 5 (+ long: 0); native 0 / 0 of 1 |
| posit8 es2 + pow2 scale | exact / native | 4.07·10⁻² / 9.0·10⁻² | 6.7·10⁻⁷ / – | exact 0 / 0 of 5; native energy 7.7 ps |
| posit8 es0 + pow2 scale | exact / native | 5.2·10⁻² / 8.4·10⁻² | 2.7·10⁻⁶ (n=1) / – | native energy 4.7 ps |

* **Force error:** calibrated int8 is best at 8 bits (1.8 %, already below the model's own 2.7 % error against EMT), followed by scaled
  posit8 es1 (2.3 %) and MXINT8 (2.4 %). Unscaled posits suffer from range placement: the backward signals are about 0.1-0.5. Es0
  is catastrophic unscaled (17.5 %), but a single power-of-two scale fixes most of that.
* **Accumulation is decisive for posit8:** posit8-rounded running sums are 2.5-9x worse and destabilise the dynamics within 0.02-7.7 ps.
  With the 128-bit quire no posit8 variant crossed the energy threshold in 5 x 10 ps (two runs fused atoms; see 5.3). FP8 behaves the same way. MX block dot products are exact
  in int32/FP32 anyway, so for MX "native" equals "exact".
* **Energy behaviour does not follow force RMSE.** int8 has the lowest force error but diffuses energy about 2x faster than MXINT8 or scaled
  posit8 es1 + quire (D_E measured before any fusion); the replica ranges do not overlap. All three use exact accumulation. The robust contrast is *static* versus *dynamic or
  tapered* scaling. A plausible but untested mechanism: static per-tensor activation scales under-use the 8-bit range for the many small
  backward-signal entries, where the calibrated range is used to only about 64 %. Clipping was checked and ruled out: no activation in the
  NVE trajectory exceeded its calibration range.
* **Diffusion over replicas without failure (mean ± s.e.):** MXINT8 +6 ± 3 % (n=3), scaled posit8 es1 + quire +9 ± 6 % (n=4), and **int8 +14 ± 5 %** (n=5).
  The float64 replica scatter is ±6.3 % per run. int8 is the one 8-bit scheme whose mean D lies clearly outside the float64 band.
  Its drift signs are mixed (−4·10⁻⁴ to +5·10⁻⁴ eV/atom/ps), so this is not heating. It points to a small systematic bias in the
  int8-quantized force field; I did not diagnose it further. Structure (RDF) was unaffected in every 8-bit run that did not fuse atoms.

### 5.3 A failure the energy metric cannot see: the MLIP's hole (`tables/mlip_fusion*.md`)
A post-hoc structural check (`scripts/min_distance_mlip.py`, minimum pair distance per frame) found 12 trajectories in which two Cu atoms
came within 0.03-0.16 Å of each other. The training data never go below 1.91 Å, and no float64/float32/posit32 production run went
below 1.84 Å. The cause is the model, not the arithmetic. Dragging one atom towards its nearest neighbour in a float64 liquid frame
costs +0.5 eV at 2.0 Å and +1.8 eV at 1.8 Å; then the energy *falls* to +0.3 eV at 1.6 Å, about 0 at 1.4-1.0 Å, and −0.17 eV at 0.3 Å.
The network extrapolates with no repulsive wall. The float64 reference Hamiltonian is equally blind, so energy conservation stays
"fine" after the fusion. Fusion (pair distance < 1.5 Å) is therefore counted as an instability in all MLIP statistics, and every D_E,
D and RDF value above uses only the part of a run before the first failure.

| scheme (dedicated probe: 60 x 10 ps each, perturbed starts) | simulated ps | fusions | rate per ns (95 % CI) |
|---|---|---|---|
| float64 whole pipeline | 600 | 1 | 1.7 (0.0-9.3) |
| int8 network | 584 | 5 | 8.6 (2.8-20.0) |
| MXINT8 network | 576 | 5 | 8.7 (2.8-20.3) |

* **float64 dynamics falls into the hole too**, at about 1.7 per ns at 1700 K: the barrier is about 1.8 eV, roughly 12 kT. In the main grid,
  fusions also hit the 16-bit networks (1 of 14 runs), the 16-bit whole pipelines (2 of 31: bfloat16 native at 7 ps, posit16 es2 native
  at 16 ps of a 30 ps run) and the 8-bit networks with exact accumulation (5 of 45).
* 8-bit networks raise the rate about 5x (10 vs 1 events in 1160 vs 600 ps; one-sided conditional binomial p = 0.07). int8 and MXINT8
  are indistinguishable (5 vs 5). The apparent int8 0/6 vs MXINT8 3/6 contrast in the smaller replica set was chance.
* **The lesson for precision studies of MLIPs:** check structure, not only energy. Quantization noise (energy random walk) makes a
  trajectory find the model's extrapolation holes faster. Hardening the model (a ZBL-type repulsive prior, or short-distance training data)
  matters more than the number format for this failure mode.

![Fig. 7: The MLIP network at 8 bits: force error, energy diffusion over 5 runs (× = unstable) and diffusion-coefficient deviation, for every operand format with exact and native accumulation.](figures/fig7_mlip_8bit.png)
*Fig. 7: The MLIP network at 8 bits: force error, energy diffusion over 5 runs (× = unstable) and diffusion-coefficient deviation, for every operand format with exact and native accumulation.*

## 6. Hardware cost and the Pareto picture (Figs. 9, 10; `tables/hw_summary.md`, `tables/pareto_*.md`)

Combinational unit cost in NAND2-equivalent gates and Xilinx LUTs (Yosys 0.33; verified units only):

| format | add | mul | MAC (2 roundings) | FMA | quire/Kulisch MAC | quire→posit | MX per element |
|---|---|---|---|---|---|---|---|
| IEEE float32 | 3303 / 993 | 6865 / 2501 | 9402 / 3171 | 10916 / 3628 | - | - | - |
| bfloat16 | 1204 / 335 | 1217 / 375 | 2190 / 615 | 2638 / 917 | 9489 / 2576 | - | - |
| IEEE float16 | 1453 / 480 | 1809 / 600 | 2953 / 897 | 3569 / 1162 | 2728 / 770 | - | - |
| FP8 E4M3 (IEEE-style) | 593 / 182 | 438 / 140 | 935 / 291 | 1137 / 405 | - | - | - |
| posit<32,2> | 4622 / 1499 | 9411 / 3264 | 14121 / 4458 | - | 19508 / 4988 | 15478 / 4575 | - |
| posit<16,2> | 2035 / 696 | 2453 / 798 | 4480 / 1632 | - | 7029 / 1915 | 7086 / 3254 | - |
| posit<16,1> | 2012 / 711 | 2654 / 824 | 4688 / 1716 | - | - | - | - |
| posit<8,2> | 847 / 302 | 603 / 149 | 1435 / 539 | - | 2621 / 579 | 3145 / 1233 | - |
| posit<8,0> | 862 / 362 | 787 / 193 | 1605 / 602 | - | - | - | - |
| int8 | - | 613 / 155 | 859 / 189 | - | - | - | - |
| MXINT8 | - | - | - | - | - | - | 704 / 173 |
| MXFP8 E4M3 | - | - | - | - | - | - | 761 / 164 |

* **At 16 bits, posits cost about 1.5x a float16 MAC** (posit16 es2: 4480 vs 2953 NAND2-eq), and are 2x more accurate (es2) to
  3x more accurate (es1). A posit16 MAC is still under half a float32 MAC (9402).
* **Exact accumulation is cheap for float16 and expensive for bfloat16.**
  * The float16 Kulisch MAC (112-bit register) is **smaller** than a rounded float16 multiply-then-add: 2728 vs 2953. Dropping the
    second normalise/round stage pays for the wide adder.
  * The posit16 256-bit quire MAC costs 1.6x a posit16 MAC (7029 vs 4480), plus a 7086-gate quire→posit rounding unit
    that is amortised over a whole dot product.
  * bfloat16's 8-bit exponent forces a 554-bit Kulisch register: 9489 gates, the price of a float32 MAC.
* **8-bit units:** MXINT8 704 per element, MXFP8 761, int8 MAC with int32 accumulation 859, FP8 E4M3 MAC 935, posit8 es2 MAC 1435,
  posit8 128-bit quire MAC 2621. **Posit8 is the most expensive 8-bit option and is not the most accurate** (Fig. 10).
* **Pareto frontier for MD forces (LJ, Fig. 9):** float16 + Kulisch → posit16 es1 → float32 → posit32. Two points stand out:
  * posit16 es1 dominates posit16 es2 + quire, giving lower error and lower D_E at two-thirds of the cost;
  * float32 gives five orders of magnitude lower force error than any 16-bit format for 2x the cost of posit16.

  For energy conservation the frontier has a cliff between 16 and 32 bits. No 16-bit format, posit or float, with or without
  quire, approaches float32's energy behaviour.
* **For the 8-bit network (Fig. 10):** MXINT8 is the cheapest unit, and it and int8 have the lowest force error and the lowest
  energy diffusion among 8-bit options. Posit8 with a quire costs 3x more than MXINT8 for higher error.
* Caveat: these are combinational gate counts from a generic flow. Pipelining, technology mapping and timing closure can move
  ratios by tens of percent. Read them as a proxy.

![Fig. 9: LJ fidelity vs MAC-unit cost (Yosys NAND2-equivalents; verified units only). Grey band = Pareto frontier among stable configurations.](figures/fig9_pareto.png)
*Fig. 9: LJ fidelity vs MAC-unit cost (Yosys NAND2-equivalents; verified units only). Grey band = Pareto frontier among stable configurations.*

![Fig. 10: Network-format fidelity vs MAC cost for the Cu MLIP (MX costs per element of a 32-wide block unit).](figures/fig10_pareto_nn8.png)
*Fig. 10: Network-format fidelity vs MAC cost for the Cu MLIP (MX costs per element of a 32-wide block unit).*

## 7. Hypotheses: verdicts

| | hypothesis | verdict | evidence |
|---|---|---|---|
| H1 | Fixed-point positions + posit16 forces + exact accumulation conserve energy as well as float32 throughout | **Rejected** | Over 4 independent LJ starts, fixed64 + posit16 es2 + quire gives D_E 3.7·10⁻⁸ vs 4.4·10⁻⁹ for float32 throughout (8.4x), with fluctuation 4.9·10⁻⁴ vs 1.16·10⁻⁴. The best 16-bit variant (posit16 es1 + quire) is still 3.1x worse. Energy random-walks (α ≈ 0.35) instead of staying bounded (α ≈ 0). The same holds in the MLIP (Fig. 3, 12). 250 τ long runs: max |ΔE|/N 4.7·10⁻⁴ (float32) vs 5.6·10⁻³ (posit16 es2 + quire) and 2.4·10⁻³ (es1 + quire); the 16-bit D_E is unchanged from the 50 τ estimate, confirming diffusion. |
| H2 | Exact accumulation matters more for long-run energy drift than the force format | **Rejected** (accumulation is a real but second-order effect) | D_E across 16-bit force formats (all with quire): float16 1.2·10⁻⁷ → posit16 es2 3.7·10⁻⁸ → posit16 es1 1.4·10⁻⁸ (8.5x). Quire vs native at fixed format: 1.4x (float16), 1.6x (posit16 es2), 1.6x (posit16 es1; replica ranges disjoint). MLIP whole pipeline (4 runs each): quire/native D_E ratio 0.99-1.18, i.e. no measurable effect, vs 6x across formats. Force RMSE moves by ≤15 % with the quire. Exception: within long dot products whose operand error is otherwise small (the 8-bit or 16-bit network), exact accumulation dominates (3-9x lower force error, and stability for posit8). |
| H3 | At 8 bits, posit8 gives lower force error and longer NVE stability than int8 | **Rejected for force error; not supported for stability** | Force error: int8 1.83 % < best posit8 (scaled es1, quire) 2.28 % < MXINT8 2.44 % < unscaled posit8 3.6-17.5 %. Stability: no exact-accumulation 8-bit run crossed the energy threshold. Atom fusion (MLIP hole) hit 1 of 5 runs each for posit8 es1 and scaled es1 and 0 of 5 for int8; the dedicated probe gives int8 = MXINT8 = 8.6-8.7/ns, so there is no evidence that posit8 lasts longer than int8. Energy diffusion before failure: scaled posit8 es1 + quire ≈ MXINT8, both 2x better than int8. Unscaled posit8 is 2-4x worse than int8, and native-accumulation posit8 is unstable. Posit8 hardware costs 1.7x (MAC) to 3.7x (quire MAC) an MXINT8 element. |


## 8. Limitations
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
* **MLIP hole.** The model has an unphysical short-range hole (Section 5.3). Fusion rates are properties of *this* model at 1700 K, and
  the format comparison of rare-event rates rests on 1-10 events per scheme. The structural check was added after the main analysis,
  when a long-run RDF anomaly exposed it. It lives in `scripts/` (the locked metrics are unchanged) and is applied to every MLIP run.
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
