# What the compiler does with the emulated formats (GCC 13.3, x86-64)

Reproduce: `bash analysis/asm/run_all.sh` (builds the kernels, walks the call graphs, runs the
flag-sensitivity experiment; ~5 min).

## 1. Posit and small-float arithmetic is pure integer code
`kernels.cpp` wraps single operations in `extern "C"` functions compiled with the engine's flags
(`-O2 -ffp-contract=off -fno-fast-math`). `callgraph.py` walks each kernel's full call graph in the
linked binary (direct calls and tail-call `jmp`s) and classifies every reachable instruction
(`callgraph_summary.json`):

| kernel | functions reached | instructions | FP-hardware instr. | FMA | integer multiply |
|---|---|---|---|---|---|
| posit<16,2> `a*b` | 5 | 747 | 0 | 0 | 1 `imul` (significand product) |
| posit<16,2> `a+b` | 7 | 1170 | 0 | 0 | 0 |
| posit<16,2> `a/b` | 5 | 987 | 0 | 0 | 3 |
| posit<8,2> `a*b` | 3 | 392 | 0 | 0 | 1 |
| IEEE fp16 (Universal cfloat) `a*b` | 5 | 608 | 0 | 0 | 1 |
| quire += quire_mul(a,b) (posit16) | 3 | 834 | 0 | 0 | 1 |
| quire -> posit16 resolve | 3 | 403 | 0 | 0 | 0 |
| double -> posit16 | 2 | 234 | 0 | 0 | 0 |
| posit16 -> double | 3 | 494 | 11 (`addsd`, `ldexp`, x87 `fld/fstp`) | 0 | 0 |
| posit16 sqrt (engine: sqrt in double, round once) | 4 | 730 | 13 incl. 1 `sqrtsd` | 0 | 0 |
| float `a*x+y` | 1 | 5 | `mulss`+`addss` | **0** | - |
| double `a*x+y` | 1 | 5 | `mulsd`+`addsd` | **0** | - |

* The emulated arithmetic never borrows the FPU. The significand product is one `imul`. Normalisation
  uses `bsr`, since the baseline x86-64 target has no `lzcnt`. Regime/exponent decoding and encoding
  are shift/mask/branch code on `uint8_t` limbs: Universal's default block type for posit<16,2>
  is `unsigned char`. That is why one posit16 op costs about 700–1200 instructions and 30–60 ns.
* The only FP instructions on the posit path are in conversion *to* double (building the value with
  `ldexp`/`addsd`; exact, since every posit16 value is a double) and in the deliberate design choice
  of evaluating sqrt/exp/tanh/cos in double and rounding once.
* The compiler does **not** constant-fold posit expressions (`k_constfold`: 1839 instructions
  reached for `posit(1.5)*posit(2.25)+posit(0.1)`), so no compile-time double evaluation can sneak in.
* With `-ffp-contract=off` there is no FMA in the float/double kernels. FMA would fuse `a*x+y` into
  one rounding and silently change the emulated arithmetic of the float formats.

## 2. Exhaustive value checks
* All 65,536 posit<16,2> and all 256 posit<8,2> bit patterns: Universal's value equals SoftPosit's,
  and double -> posit -> double round-trips exactly (`p16_exhaustive.cpp`, `p_exhaustive_check.py`).
* Random-operand checks of +, -, *, /, sqrt and 32-term quire dot products against SoftPosit / numpy /
  ml_dtypes: 0 mismatches (`engine/tests/fmt_check.py`).

## 3. Do optimisation flags change the physics? (`opt_sensitivity.sh` -> `opt_sensitivity.txt`)
300 LJ steps, bitwise comparison against the production build (`-O2 -ffp-contract=off`):

| flags | FMAs in binary | f32 forces | posit16 / fp16 forces, float64 positions | posit16 / fp16 forces, fixed-point positions |
|---|---|---|---|---|
| `-O0` | 0 | identical | identical | identical |
| `-O3 -march=native -ffp-contract=off` | 0 | identical | identical | identical |
| `-O3 -march=native` (GCC default contraction) | 46-75 | **different** | **different** | identical |
| `-O3 -march=native -ffast-math` | 54-75 | **different** | **different** | trajectory (velocities) identical; only the 1-ulp output offset differs |

Reading:
* With contraction disabled, the optimiser is value-preserving at every level, so `-O3 -march=native` would be a safe speed-up.
* GCC's default `-ffp-contract=fast`, which takes effect once FMA hardware is enabled, rewrites float32 force arithmetic
  and the float64 position integrator. A posit run with float64 positions changes too, **only because of the
  float integrator**. The posit arithmetic itself cannot be contracted.
* Fixed-point positions plus emulated forces make the dynamics independent of the compiler: even under
  `-ffast-math` the velocities stay bitwise identical. The only change is a reassociated 1-ulp expression
  in the reporting of unwrapped coordinates (`x0 = xu - w + x*sx`), which is not part of the state.
  This is the same property that makes these runs exactly time-reversible.
