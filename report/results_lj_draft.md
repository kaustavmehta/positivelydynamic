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

* At equal width, **posits beat IEEE floats on accuracy**:
  * posit32 forces are 15x more accurate than float32;
  * posit16 es1 is 3.5x more accurate than float16, and posit16 es2 2x;
  * posit16 es1 is 27x more accurate than bfloat16.

  This is the tapered-precision advantage seen by Klöwer et al. in weather models, carried over to MD. LJ in reduced units keeps the
  quantities near 1, where posits have their extra bits.
* The quire barely changes the force error (≤ 15 %). Most of the error is made *before* accumulation: in r², 1/r⁶ and the force
  prefactor, each rounded in the format. Pair sums are short (about 40 terms per atom).
* 8 bits cannot represent LJ forces. Every posit8 variant has 37-80 % error.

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

* **Position format barely matters once forces are 16-bit.**
  * fixed64 positions give results identical to float64.
  * fixed32 and float32 positions add nothing visible on top of 16-bit force noise (Fig. 2).
  * With float64 or float32 forces, float32/fixed32 positions are also inside the reference band over 50 τ. At this system size and
    run length, MINT32's position-precision effect is below our noise floor.
* **Force quantization suppresses chaotic amplification of tiny perturbations.** With posit16 forces, float64-position and
  fixed64-position trajectories stay within 10⁻¹² σ over all 10⁴ steps, despite starting 10⁻¹⁹ apart and a Lyapunov time of
  about 1 τ. Fixed32 positions (10⁻⁹ apart) decorrelate within 10 τ. A rounded force is piecewise constant in the positions:
  perturbations below the rounding granularity never change it, until one crosses a rounding boundary.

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

### 4.4 Observables (Fig. 6; `tables/lj_all_runs.md`)
* All 56 stable seed-1 configurations have diffusion coefficients within ±14 % (−13.4 % to +12.9 %) of the float64 mean. The float64 replicas themselves spread ±16 % (2σ).
  RDF deviations (RMS over r) are 0.006-0.012, the same as the replica-to-replica spread of 0.006-0.010.
* **At these system sizes and run lengths, no 16-bit or wider format produced a detectable structural or dynamical bias.** The degradation
  shows only in energy conservation, which is the more sensitive test.
