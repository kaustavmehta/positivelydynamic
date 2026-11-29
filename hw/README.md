# Hardware-cost proxy for MD number formats

This directory produces a reproducible table of **synthesized cost of
combinational (non-pipelined) arithmetic units** for IEEE floats, posits,
quire / Kulisch exact accumulators, int8 / fixed point and OCP MX block dot
products, together with **functional verification of every synthesized unit**
(RTL simulation *and* simulation of the synthesized gate netlist against an
exact reference).

```
./run_synth.sh          # 22-28 min with 2 jobs; regenerates everything from scratch
```

Outputs:

| file | content |
|---|---|
| `results/hw_cost.csv` | main table: `format,unit,bits,source,gates_total,nand2_eq,luts,logic_depth,verified,notes` |
| `results/verification.csv` | per unit: #vectors, RTL mismatches, mismatch categories, gate-level vectors / mismatches, reference used |
| `results/hw_cost_detail.csv` | per-cell-type breakdown (generic gates and Xilinx primitives incl. CARRY4/MUXF7/MUXF8) |
| `results/mismatch_examples.txt` | example failing vectors (PACoGen only) |
| `results/synth_logs/*.log` | Yosys logs (CPU-time / temp-dir lines stripped so they are deterministic) |
| `results/tool_versions.txt` | tool versions and settings used |
| `results/pacogen_add_analysis.txt` | PACoGen adder mismatches split into tie / non-tie cases |
| `results/reference_selfcheck.txt` | reference models vs Universal / numpy / ml_dtypes |

**Important caveat.** Gate counts, NAND2-equivalents, LUT counts and logic
depth are a *proxy* for silicon cost. There is no place-and-route, no timing
closure, no power analysis, and the gate "library" is Yosys/ABC's generic
2-input gate set with an assumed area weight table. Adders and multipliers
are whatever Yosys' default `synth` techmapping produces (ripple-carry adders,
array multipliers, no Booth, no carry-lookahead), and ABC is run area-oriented
(no delay target). Absolute numbers will differ from a real standard-cell
flow; ratios between units built in the same way are the meaningful quantity,
and even those can shift by tens of percent with a different adder/multiplier
architecture.

## Flow (all steps in `run_synth.sh` -> `gen/flow.py`)

1. **prep** – copies PACoGen's `posit_add.v` / `posit_mult.v` from
   `../third_party/PACoGen` into `build/pacogen/` with every module name
   prefixed (`pa_`/`pm_`; the two files define different modules with the same
   names). Copies the vendored HardFloat release into `build/hardfloat/` and
   applies one documented patch (below). Generates one wrapper module per unit
   (`build/wrap/*.v`, flat ports `x` = packed inputs, `y` = output). Builds the
   Universal-library reference program `gen/posit_ref.cpp`.
2. **vectors** – seeded (`seed = 20241128 + crc32(unit name)`) test vectors and
   expected results (`build/vec/`).
3. **sim** – iverilog RTL simulation of the wrapper with `tb/tb_generic.v`,
   output compared with the reference.
4. **synth** – Yosys 0.33, per unit, same scripts for every unit:
   * generic: `read_verilog …; hierarchy -check -top X; synth -flatten -top X;
     abc -g AND,NAND,OR,NOR,XOR,XNOR,ANDNOT,ORNOT,MUX; opt_clean; stat; ltp -noff;
     write_verilog -noattr` → `gates_total` (= number of cells, including the
     `$_NOT_` cells ABC adds), `nand2_eq`, `logic_depth` (= `ltp -noff`, longest
     topological path in cells on the generic netlist).
   * FPGA: `synth_xilinx -flatten -nodsp -top X; stat` → `luts` = LUT1..LUT6
     (7-series). `-nodsp` so multipliers are built from LUTs/CARRY4 instead
     of hiding in DSP48s. CARRY4 / MUXF7 / MUXF8 counts are in
     `hw_cost_detail.csv`.
5. **gatesim** – the synthesized generic-gate netlist is simulated with iverilog
   on the first `HW_GATE_NV` (=5000) vectors of the unit and compared both with
   the reference and with the RTL simulation output (checks that what was
   counted is what was verified).
6. **csv** – writes the result tables.

Determinism: fixed seeds, `PYTHONHASHSEED=0`, sorted iteration, no
timestamps in outputs; ABC is deterministic for identical input. Running
`run_synth.sh` twice produces byte-identical CSVs (checked, see "Checks").

### NAND2-equivalent weights

Approximate ratios of X1 cell areas to NAND2_X1 in the Nangate 45 nm Open Cell
Library (rounded):

| cell | NOT | NAND | NOR | AND | OR | ANDNOT | ORNOT | XOR | XNOR | MUX |
|---|---|---|---|---|---|---|---|---|---|---|
| weight | 0.67 | 1.00 | 1.00 | 1.33 | 1.33 | 1.33 | 1.33 | 2.00 | 2.00 | 2.33 |

(ANDNOT/ORNOT have no direct X1 2-input cell in that library; they are given
the AND/OR weight.)

## Sources

| source | version | used for |
|---|---|---|
| Berkeley HardFloat, Verilog Release 1 (John R. Hauser) | `HardFloat-1.zip` from http://www.jhauser.us/arithmetic/HardFloat.html, sha256 in `vendor/HardFloat-1.zip.sha256` (`6b3757c9…b14b`); vendored unchanged in `vendor/HardFloat-1/` | all IEEE fp32/fp16/bf16/fp8 units |
| PACoGen (Manish Kumar Jaiswal) | `third_party/PACoGen` commit `5f6572c9c3862b74e158f31ada4f36942522fd89` (2019-08-16) | posit add / mult (`source=PACoGen…`), its `data_extract_v1` decoder in the quire MAC, its `LOD` leading-zero counter in all in-house posit units |
| stillwater-sc Universal | `third_party/universal` commit `19ba06a8006a9d48ef341fd36ddd684b8b088ef7` | posit reference results (`gen/posit_ref.cpp`) |
| this work | `rtl/*.v` | in-house posit add/mul/MAC, quire MAC, quire→posit, Kulisch fp MAC, MX dot products, int/fixed units |

Tools: Yosys 0.33 (git 2584903a060), Icarus Verilog 12.0, g++ 13.3, Python
3.13, numpy 2.5.5, ml_dtypes 0.7.0 (see `results/tool_versions.txt`).

The GitHub-hosted float cores (cvfpu/fpnew, sv2v) were not reachable from this
machine (proxy 403 for github.com); HardFloat was downloadable and is the
preferred established core anyway.

### HardFloat patch (applied to the build copy only)

`addRecFN.v`: `localparam alignDistWidth = clog2(sigWidth);` →
`clog2(sigWidth + 3)`. With the original line, the far-path alignment
distance saturates at `2^clog2(p)-1`, which is smaller than `p+3` when the
precision `p` is (close to) a power of two. For bfloat16 (p=8) this produced
wrong sticky bits (e.g. `1.0 + 2^-133` returned `1.0+ulp`; ~40% of our bf16
add vectors failed), and for fp8 E4M3 (p=4) the module did not elaborate at
all. HardFloat's documentation states that only fp16/32/64/128 were tested.
For fp16 (p=11) and fp32 (p=24) the patched expression evaluates to the same
value as the original, so those units are unaffected. After the patch all
HardFloat units pass (exhaustively for fp8).

## Units and what they compute

All units are purely combinational. "IEEE in/out" means the HardFloat
wrappers include the conversion from the IEEE encoding into HardFloat's
recoded format (`fNToRecFN`) on every input and back (`recFNToFN`) on the
output, so all float, posit and integer units take/return their standard
encodings. Rounding mode inputs are tied to round-to-nearest-even and the
exception flag outputs are left unconnected, so synthesis removes the
other rounding modes and flag logic.

### IEEE floats (Berkeley HardFloat)
* `fp32` (8/23), `fp16` (5/10), `bf16` (8/7), `fp8_e4m3` (4/3):
  `add`, `mul`, `mac` (= `mulRecFN` then `addRecFN`, two roundings,
  intermediate kept in recoded form), `fma` (`mulAddRecFN`, one rounding).
* Full IEEE 754 semantics: subnormals in and out, RNE, Inf/NaN, signed zero
  (RISC-V specialization: canonical NaN). bf16 therefore **includes
  subnormal support** (some bf16 hardware flushes them).
* `fp8_e4m3` here is the *IEEE-style* E4M3 (exponent 1111 = Inf/NaN, max
  240), not the OCP/MX E4M3FN encoding (max 448, no Inf); HardFloat has no FN
  mode. The MXFP8 unit below uses the OCP FN encoding.

### Posits
* `source=PACoGen`: PACoGen `posit_add` / `posit_mult` with parameters
  `N, es`; `mac` = mult then add (two roundings).
  **posit<8,0> cannot be generated by PACoGen**: with `es=0` the code
  declares zero-width exponent fields and part-selects such as
  `xin_tmp[7:8]` fail to elaborate (iverilog: "part select xin_tmp[7:8] is out
  of order"). posit<8,0> is therefore provided only by the in-house core.
* `source=this work`: in-house posit<N,ES> decoder / multiplier / adder
  (`rtl/posit_core.v`, ES ≥ 0) with Posit-Standard-2022 rounding
  (`posit_encode` in `rtl/common.v`: round-to-nearest-even on the encoding,
  saturate to ±minpos/±maxpos, never round to 0 or NaR), and `mac` = own mult
  then own add. The adder uses a guard/round/sticky alignment path and a
  leading-zero normalizer; the multiplier forms the exact significand product.
  These are standard-conforming (0 mismatches against Universal) and serve
  both to cover posit<8,0> and as a cross-check of PACoGen's cost.

### Quire / Kulisch exact accumulation (this work)
* `posit{8,16,32}_2 quire_mac`: `q' = q + a*b` exactly. Quire = 16·n bits
  (128 / 256 / 512) two's complement fixed point with lsb weight
  minpos² = 2^(16-8n) (= 2^-48, 2^-112, 2^-240), NaR = `100…0`, sticky
  (NaR operand or NaR quire → NaR quire). Datapath: two PACoGen
  `data_extract_v1` decoders, exact (F+1)×(F+1) significand multiply
  (F = n-5), barrel shift of the product to its quire position, conditional
  negate, 16n-bit add. (The rounding of the product is not needed: posit
  products are always multiples of minpos², so the shift never drops a 1.)
* `posit{8,16,32}_2 quire_to_posit`: quire → posit with Standard-2022
  rounding: negate, leading-zero count (PACoGen LOD), normalize, extract n
  fraction bits + sticky, `posit_encode`.
* `fp16 / bf16 kulisch_mac`: `{flag,acc}' = {flag,acc} + a*b` exactly, with
  subnormals. Accumulator width = product magnitude range + 31 carry-guard
  bits + sign: fp16 112 bits (lsb 2^-48), bf16 554 bits (lsb 2^-266). The
  `flag` bit is a sticky "Inf/NaN seen" bit; Inf vs. NaN and the sign of Inf
  are not tracked (simplification). No final acc→float rounding unit was
  built for the float Kulisch accumulators (only for the posit quires).

### MX (OCP Microscaling Formats v1.0), 32-element blocks (this work)
* `mxint8 block_dot32`: inputs two E8M0 scales and 2×32 int8 elements
  (implicit 2^-6 scale). 32 signed 8×8 multipliers, exact 5-level adder tree
  (21-bit result), 9-bit scale-exponent add, NaN if a scale is 0xFF. Output
  `{nan, sa+sb, sum}` with value `sum · 2^-12 · 2^(sa+sb-254)`.
* `mxfp8_e4m3 block_dot32`: OCP E4M3FN elements (bias 7, subnormals, NaN =
  S.1111.111). Each product is exact: 4×4-bit significand product, shifted
  by `Ea+Eb-2` (0…28) into a 36-bit fixed-point word (lsb 2^-18), negated by
  sign; exact adder tree to 42 bits; scale add; NaN if any element is NaN or
  a scale is 0xFF.
* Simplifications (both): the dot product is computed exactly (the spec
  leaves the internal precision implementation-defined; real designs often
  truncate the aligned products), and the final normalization / conversion of
  `(sum, exponent)` to FP32 and accumulation across blocks is **not**
  included. `mac_per_element` rows are `block_dot32 / 32` (derived, not a
  separate synthesis).

### Integer / fixed point (this work)
`int8 mul` (signed 8×8→16), `int8 mac` (acc32 + int8·int8, wraps),
`fixed32 add`, `fixed64 add` (two's complement, wraps), `fixed32 mul`
(signed 32×32 → full 64-bit product; Q-format rescaling is wiring only, no
rounding logic).

## Verification

Every unit in the table is simulated at two levels: RTL (all vectors) and the
synthesized generic-gate netlist (first 5000 vectors; for every unit the
gate-level outputs were identical to RTL outputs).

References:
* **Posits**: Universal `sw::universal::posit<n,es>` (add, mul, and mac =
  round(round(a·b)+c)). For add/mul each vector is additionally checked
  against an independent exact-rational model (`gen/numref.py`, Fractions +
  Standard-2022 bit-string RNE); the agreement count is in
  `verification.csv` (it was 100% everywhere). `gen/selfcheck.py` checks the
  Python posit decoder against Universal for every posit8 / posit16
  encoding, and the float model against numpy / ml_dtypes
  (`results/reference_selfcheck.txt`, 0 mismatches).
* **Floats**: exact rational arithmetic (Fractions) followed by one RNE
  rounding with subnormals / overflow (`gen/numref.py`); cross-checked
  against numpy (fp16/fp32) and ml_dtypes (bfloat16, float8_e4m3,
  float8_e4m3fn) on random vectors before use. NaN results are compared as
  "is NaN" (payload ignored); signed zeros are compared exactly.
* **Quire / Kulisch / MX / integer**: exact Python integers / Fractions; the
  quire→posit reference is the exact quire value rounded with the
  Standard-2022 model. Quire inputs are states taken from random exact
  accumulation chains (1–64 products, mixtures of uniform-random encodings,
  MD-like magnitudes 2^±10, and extreme values), plus random full-width
  states (wrap-around) and NaR.

Vector sets: posit8 / fp8 / int8-mul add & mul are **exhaustive** (65536
pairs); others use 100 000 seeded random vectors (mixture of uniform
encodings, near-cancellation pairs, subnormals / extreme regimes) plus all
pairs/triples of special values; MX uses 20 000 random blocks incl.
max-magnitude and cancellation blocks.

### Verification results (from `results/verification.csv`)

| units | vectors (RTL) | RTL mismatches | gate-level (5000 vec) |
|---|---|---|---|
| HardFloat fp32/fp16/bf16/fp8 add, mul, mac, fma (16 units) | 65 536 (fp8 add/mul, exhaustive) or 100 400–101 400 | **0** | 0 mismatches, identical to RTL |
| in-house posit add/mul/mac, posit<32,2>,<16,2>,<16,1>,<8,2>,<8,0> (15 units) | 65 536 (8-bit add/mul, exhaustive) or 100 196 | **0** | 0, identical to RTL |
| posit quire MAC (128/256/512 b) and quire→posit (6 units) | 104 828–110 048 | **0** | 0, identical to RTL |
| fp16 / bf16 Kulisch MAC | 110 006 / 110 005 | **0** | 0, identical to RTL |
| MXINT8 / MXFP8 block dot (32 elements) | 20 000 blocks each | **0** | 0, identical to RTL |
| int8 mul (exhaustive), int8 mac, fixed add32/add64/mul32 | 65 536 / 100 003 | **0** | 0, identical to RTL |
| **PACoGen** posit add / mul / mac | see below | **nonzero** | gate netlist identical to RTL (so the mismatches are in the RTL, not synthesis artefacts) |

PACoGen mismatch rates against the Posit Standard 2022 (Universal):

| unit | vectors | mismatches | rate | breakdown (`@central` = correct result in [1/16, 16]) |
|---|---|---|---|---|
| posit<32,2> add | 100 196 | 2 771 | 2.77 % | 1-ulp: 1 716 central, 1 055 tails |
| posit<32,2> mul | 100 196 | 17 | 0.017 % | 7 one-ulp (tails), 10 rounds to 0 instead of ±minpos |
| posit<32,2> mac | 100 196 | 1 389 | 1.39 % | mostly 1-ulp |
| posit<16,2> add | 100 196 | 2 611 | 2.61 % | 1-ulp: 1 640 central, 971 tails |
| posit<16,2> mul | 100 196 | 234 | 0.23 % | 32 central 1-ulp, 147 tails 1-ulp, 55 underflow to 0 |
| posit<16,2> mac | 100 196 | 1 366 | 1.36 % | mostly 1-ulp |
| posit<16,1> add | 100 196 | 3 439 | 3.43 % | 1-ulp: 2 956 central, 483 tails |
| posit<16,1> mul | 100 196 | 177 | 0.18 % | 31 central, 75 tails, 71 underflow to 0 |
| posit<16,1> mac | 100 196 | 2 371 | 2.37 % | mostly 1-ulp |
| posit<8,2> add (exhaustive) | 65 536 | 3 100 | 4.73 % | 1-ulp: 1 027 central, 2 073 tails |
| posit<8,2> mul (exhaustive) | 65 536 | 6 034 | 9.21 % | 808 central, 4 664 tails 1-ulp, 562 underflow to 0 |
| posit<8,2> mac | 100 196 | 9 062 | 9.04 % | incl. 3 372 "nonzero result where exact answer is 0" (consequence of the mult underflow / rounding) |

Diagnosis (from `results/pacogen_add_analysis.txt` and inspection of the
source; random vectors are biased towards hard cases — near-cancellation and
similar-magnitude pairs — so these rates are not "typical-workload" error
rates):
* **Adder, exact ties rounded to the odd neighbour**: of the add mismatches,
  1 983 (posit32), 1 986 (posit16,2), 2 633 (posit16,1), 1 194 (posit8) are
  exact midpoints that PACoGen rounds to the *odd* encoding, none to the even
  one (RNE requires even).
* **Adder, no sticky bit from the alignment shifter**: the remaining add
  mismatches (788 / 625 / 806 / 1 906) are not value-midpoints; PACoGen
  returns the other neighbour, consistent with the alignment shifter
  (`DSR_right_N_S`, N bits wide) discarding shifted-out bits instead of
  OR-ing them into a sticky bit. (For posit8 most of these are in the tails,
  where the regime truncation below also applies and value-midpoints are not
  encoding midpoints.)
* **Rounding disabled for long regimes**: `tmp1_o_rnd = (r_o < N-es-2) ?
  rounded : truncated` — near minpos/maxpos the result is truncated, and the
  multiplier then returns 0 for products below minpos (the 2022 standard
  requires saturation to ±minpos). No NaR-handling mismatches were observed.
* The MAC mismatches combine both effects.

Because the PACoGen units are not standard-conforming, the in-house posit
cores (0 mismatches) are listed alongside them. In NAND2-eq. the in-house
adder is 12–15 % larger than PACoGen's (4622 vs 4136, 2035 vs 1820, 2012 vs
1743, 847 vs 752) and the in-house multiplier is −0.5 % … +5.5 % (9411 vs
9463, 2453 vs 2349, 2654 vs 2515, 603 vs 574). Plausibly most of the adder
difference is the guard/round/sticky alignment path and the saturating
encoder needed for correct rounding (not separately measured).

## Results

See `results/hw_cost.csv` for the full table (all numbers below are copied
from it). NAND2-eq. per unit:

| unit | fp32 | fp16 | bf16 | fp8 e4m3 | posit<32,2> | posit<16,2> | posit<16,1> | posit<8,2> | posit<8,0> |
|---|---|---|---|---|---|---|---|---|---|
| add | 3303 | 1453 | 1205 | 593 | 4136 (P) / 4622 (own) | 1820 / 2035 | 1743 / 2012 | 752 / 847 | – / 862 |
| mul | 6865 | 1809 | 1217 | 439 | 9463 / 9411 | 2349 / 2453 | 2515 / 2654 | 574 / 603 | – / 787 |
| mac (2 roundings) | 9402 | 2953 | 2190 | 935 | 13184 / 14121 | 4119 / 4480 | 4323 / 4688 | 1316 / 1435 | – / 1605 |
| fma | 10916 | 3569 | 2638 | 1137 | – | – | – | – | – |

(P) = PACoGen (not standard-conforming, see above), own = in-house core.

Exact accumulation (MAC into wide register), NAND2-eq. / LUTs:
posit<8,2> quire (128 b) 2621 / 579; posit<16,2> quire (256 b) 7029 / 1915;
posit<32,2> quire (512 b) 19508 / 4988; fp16 Kulisch (112 b) 2728 / 770;
bf16 Kulisch (554 b) 9489 / 2576. Quire→posit rounding: 3145 / 7086 / 15478
NAND2-eq. for posit8 / 16 / 32.

Integer / MX: int8 mul 613, int8 MAC (int32 acc) 859, fixed add32 229,
add64 469, mul32x32 10623; MXINT8 32-block dot 22542 (704 per element-MAC),
MXFP8 E4M3 32-block dot 24340 (761 per element-MAC).

Things to keep in mind when reading the numbers:
* `logic_depth` is in generic 2-input cells and is dominated by Yosys'
  ripple-carry adders (e.g. 62 for a 32-bit add, 753 for the 554-bit bf16
  Kulisch accumulator, 861 for the 512-bit posit32 quire). A real design
  would use carry-select/prefix adders and carry-save accumulation (which also
  changes area). Depth is therefore a weak latency proxy, comparable only
  between units with similar adder widths.
* HardFloat units include IEEE↔recoded conversion at the ports (cost not
  separately measured); a pipeline that stays in recoded form would not pay
  it per operation.
* HardFloat supports subnormals; the PACoGen / in-house posit units have no
  subnormal concept; the bf16 / fp16 Kulisch units support subnormals.
* The MX block units are exact and omit the final FP32 normalisation, which
  favours them slightly; the per-element figure also amortises the scale
  logic.
* LUT counts are for Xilinx 7-series with `-nodsp`; on a real FPGA the
  multipliers (fp32 mul, fixed mul, int8, MX) would mostly go into DSP
  blocks.
* The FPGA flow maps adders onto CARRY4 chains (see `hw_cost_detail.csv`),
  which is why the fixed-point adders cost only 32/64 LUTs.

## Skipped / not done

* **posit<8,0> from PACoGen**: does not elaborate (zero-width fields for
  es=0); provided by the in-house core instead.
* **FMA for posits**: PACoGen has no fused multiply-add; the quire MAC is the
  posit "fused" path (exact, deferred rounding through quire→posit).
* **cvfpu / fpnew, sv2v**: GitHub unreachable from this machine (proxy 403).
* **Float Kulisch → float rounding unit**: not built (only posit
  quire→posit).
* **OCP E4M3FN scalar add/mul**: HardFloat cannot do the FN encoding; the
  scalar fp8 units are IEEE-style E4M3. The OCP FN encoding appears only in
  the MXFP8 block unit.
* Pipelined variants, timing, power and place-and-route: out of scope.

## Checks

* Determinism: `run_synth.sh` was run twice from scratch;
  `hw_cost.csv`, `verification.csv`, `hw_cost_detail.csv`,
  `mismatch_examples.txt`, all 116 Yosys logs and all test-vector files were
  byte-identical between the two runs.
* Runtime: 28 min 26 s and 22 min 26 s wall time for the two full runs with
  2 jobs on this machine (shared with other jobs). `gen/selfcheck.py`
  (≈15 s) was added to the flow after these two runs and run on its own;
  its output is `results/reference_selfcheck.txt`.
* `HW_NRAND` / `HW_GATE_NV` can be lowered for a quick smoke test (for
  example `HW_NRAND=2000 ./run_synth.sh`); the committed results use the
  defaults.

## Layout

```
run_synth.sh            top-level flow
gen/flow.py             flow steps (prep, vectors, sim, synth, gatesim, csv)
gen/units.py            unit registry: wrappers, vector generators, references
gen/numref.py           exact rational posit / float reference models
gen/posit_ref.cpp       Universal-library posit reference program
rtl/common.v            add tree, posit encoder (2022 rounding), PACoGen-based decoder
rtl/posit_core.v        in-house posit decoder / mul / add
rtl/quire.v             posit quire MAC, quire->posit, float Kulisch MAC
rtl/mx_int.v            MXINT8 / MXFP8 block dot, int8 and fixed-point units
tb/tb_generic.v         vector-file-driven testbench (used for RTL and gate netlists)
vendor/HardFloat-1/     unmodified HardFloat Release 1 sources (+ zip, sha256)
build/                  generated (wrappers, renamed PACoGen, patched HardFloat, vectors, netlists)
results/                outputs (CSV, logs)
```
