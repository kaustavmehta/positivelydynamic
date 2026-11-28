## Methods

### Emulation
* All formats except float32/float64 are emulated with stillwater-sc/universal (commit 19ba06a):
  `posit<32,2>`, `posit<16,2>`, `posit<16,1>`, `posit<8,{0,1,2}>`, IEEE binary16 and bfloat16 as
  `cfloat<16,5|8,...,subnormals>`, OCP MX blocks `mxint8` and `mxfp8` (E4M3, saturating, 32-element blocks,
  E8M0 scale). float32/float64 are native IEEE types compiled with `-ffp-contract=off`.
* Every arithmetic operation is rounded to the format: each `+ - * /` is a Universal operator on format-typed
  values. Elementary functions (sqrt, exp, cos, sin, tanh) are evaluated in double on the exact operand and rounded
  once, i.e. modelled as correctly rounded library functions.
* The "load/store only" trap is emulated separately (`*_storeonly` runs): inputs and outputs are rounded to the
  format, but the arithmetic runs in double.
* Exact accumulation: Universal's quire (posits: 16n bits; cfloat and float quires sized by `quire_traits`).
  Products enter the quire unrounded and one rounding happens at read-out. A third policy, `fix64`, is
  an Anton-style 64-bit fixed-point accumulator with a 2^-32 grid: associative and deterministic, but each
  term is rounded.
* Positions and velocities: float64, float32, or fixed point. Fixed point uses 32 or 64 bits with the box
  mapped to 2^bits and the integer wrap as the periodic boundary; velocities are fixed point with range ±vmax.
  Fixed-point increments are rounded to nearest-even, which is sign-symmetric, so the integrator is exactly
  reversible.
* Determinism: single-threaded, fixed seeds, and pair loops in a canonical (i, j) order with a cutoff test in the
  compute format. Forces are therefore a pure function of the stored positions, independent of neighbour-list
  rebuild history.

### Validation of the emulation
(see results/validation and analysis/asm/FINDINGS.md)
