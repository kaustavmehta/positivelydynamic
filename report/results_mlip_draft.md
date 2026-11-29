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
  * 16-bit pipelines random-walk: D_E posit16 es1 ≈ 4-5·10⁻⁹, posit16 es2 ≈ 1·10⁻⁸, float16 ≈ 2-3·10⁻⁸.
  * bfloat16 heats systematically: drift 2·10⁻³ eV/atom/ps, D_E ≈ 4·10⁻⁶. It is the only configuration with a structural signature:
    RDF deviation 0.02-0.03 against a replica spread of 0.010-0.014.
  * __FULLREPS__
* Diffusion coefficients for all stable whole-pipeline runs lie within −17 % to +19 % of the float64 mean (replica 2σ = ±12 %).
  posit16 es2 + quire (+19 %) and posit16 es1 native (−17 %) are just outside the band in single runs, which is not significant given
  the scatter of the replicas themselves.

### 5.2 The network at 8 bits (H3; Fig. 7; `tables/mlip_8bit.md`)
__H3TEXT__
