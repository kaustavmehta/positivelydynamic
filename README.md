# positivelydynamic

Posits, quires, IEEE floats, bfloat16, int8, FP8 and OCP MX formats in **molecular dynamics driven by a machine-learned
interatomic potential**. The study rounds after every arithmetic operation, scores every trajectory against a locked float64
reference, and compares formats against a synthesized hardware-cost proxy.

**Read the report: [`report/REPORT.md`](report/REPORT.md)**. It covers the novelty check, methods, all results, hypothesis
verdicts and limitations; figures are in `report/figures/` and tables in `report/tables/`.

## Reproduce everything
```bash
./reproduce.sh          # Linux x86-64, g++ >= 13, python3, yosys + iverilog (apt), network for pip/git
```
It creates a venv, pins third-party sources by commit, checks the locked reference hashes, builds the engines, runs the
emulation-correctness tests, every simulation, the analyses, the hardware synthesis and the figures. All steps are deterministic
(fixed seeds, single-threaded runs) and resumable: finished runs are skipped, and deleting `results/` forces a recompute. A full run
takes roughly 10-12 h on 4 cores (set `MDPOSIT_WORKERS`). The emulated posit and 16-bit runs dominate.

## Layout
| path | content |
|---|---|
| `reference/` | **locked** float64 reference (numpy LJ, ASE-EMT copper data, numpy MLIP) and metrics, with SHA-256 manifest |
| `engine/` | C++ MD engines `lj.cpp`, `mlip.cpp` (templated on position format x compute format x accumulation), `formats.hpp`, tests |
| `scripts/` | runners (`run_lj.py`, `run_mlip.py`), MLIP training, analyses, `make_figures.py` |
| `analysis/asm/` | what the compiler emits for the emulated formats, and the optimisation-flag sensitivity experiment |
| `hw/` | Yosys/iverilog hardware-cost proxy: HardFloat, PACoGen and in-house posit/quire/Kulisch/MX/int8 units, all verified |
| `data/` | small generated inputs (initial states, trained model). The EMT training set is regenerated, not stored |
| `results/` | metrics CSVs, per-run energy/RDF/MSD series, validation logs. Raw trajectories are regenerated, not stored |
| `report/` | report, figures, tables, Phase-0 novelty notes |

## Key dependencies (pinned in `reproduce.sh` / `requirements.txt`)
stillwater-sc/universal `19ba06a`, SoftPosit 0.3.4.4 (validation), microsoft/microxcaling `7bc4195` (validation),
PACoGen `5f6572c`, Berkeley HardFloat Release 1 (vendored), ASE 3.30, PyTorch 2.15 (CPU), Yosys 0.33.
