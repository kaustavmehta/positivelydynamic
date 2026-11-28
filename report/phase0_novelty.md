# Phase 0: Novelty check (posits / low precision in MD and MLIPs)

Date of search: 2026-11-28. Web search plus one full-text read (arXiv:2608.17032).
Not a systematic review: Scopus, IEEE Xplore and the CoNGA proceedings were not searched exhaustively.

## What exists

| Area | Closest work | What it shows | What it does NOT do |
|---|---|---|---|
| Posits in particle dynamics | Portegies Zwart, arXiv:2608.17032 (Aug–Nov 2026, accepted CPC) | Gravitational N-body (3-body, Plummer N=100), 4th-order Hermite (not symplectic). posit<16,1>, <32,2>, <64,3> vs fp16/bf16/fp32/fp64/fp128 using the Universal and cppposit libraries, rounding after each op, Brutus arbitrary-precision reference. 16-bit is too imprecise for any format; posit64 (Universal) is about as good as fp64; cppposit is about 10x worse. | No MD, no short-range potentials, no symplectic integrator, no reversibility test, quire use unclear, no ML, no hardware cost |
| Posits in other simulations | Klöwer, Düben & Palmer (JAMES 2020), shallow water / weather | posit16 (es=1,2) clearly beats fp16 and is close to fp32 in emulation | Eulerian PDE, not Hamiltonian particles |
| | Posit NPB (arXiv:1907.05917); Mallasén et al. (posit64 + quire, arXiv:2305.06946) | posit32 is about one digit better than fp32 on kernels; posit64 + quire gives up to 4 orders lower MSE | Linear algebra kernels only |
| | "Simple pendulum dynamics with posit arithmetic" (ResearchGate, 2024) | Toy ODE | Single DOF |
| Posits in DNNs | Deep Positron (arXiv:1812.01762), Langroudi et al. (arXiv:1903.10584) | posit8 + exact MAC beats 8-bit fixed and float on small classifiers | No regression of physical quantities, no MLIP |
| Fixed-point MD | Anton/Anton 2 (Shaw et al.; US7809535) | Fixed-point positions and accumulation make runs deterministic and bitwise reversible (400M-step test) | No posits, no MLIP |
| | OpenMM mixed precision; Tinker-HP (64-bit int force accumulation, 34 fractional bits); MINT32 (ChemRxiv 2026) | OpenMM drift on ubiquitin: single 3.98, mixed 0.217, double 0.001 kJ/mol/ns. **MINT32 argues coordinate precision, not force accumulation, drives drift (7–10x less drift with int32 coordinates)** | Classical force fields only |
| Low-precision MLIPs | MACE low-precision (arXiv:2510.23621); NVIDIA tensor-core MLIP blog; DeePMD mixed half / int (arXiv:2005.00223, 2504.15508); NVNMD quantized NN on FPGA | FP32+BF16/TF32 keeps MD ensembles; pure half-precision weights hurt force RMSE; quantized NN-MD on FPGA works | No posits, no MX, no systematic int8 vs other 8-bit formats on NVE stability |
| MX formats | Rouhani et al. (arXiv:2310.10537); INT vs FP fine-grained (arXiv:2510.25602) | Mature for LLMs | No physics simulation use found |

## Gap that remains
1. Nobody has run posits (with or without the quire) in **molecular** dynamics, with short-range potentials and a symplectic integrator. The N-body paper is the nearest neighbour and must be cited and contrasted.
2. Nobody has isolated **exact accumulation (quire / wide fixed-point) vs compute format** as separate factors for long-run NVE drift and reversibility.
3. No posit8 or MX evaluation of an **MLIP**, and no int8-vs-other-8-bit comparison judged by NVE stability rather than RMSE.
4. Nobody has put fidelity against a synthesized hardware cost for these formats in an MD context.

## Implications for the hypotheses
- **H1:** partly anticipated by Anton (fixed-point positions + accumulation). The new part is posit16 force evaluation.
- **H2:** prior evidence **points against it**. MINT32 reports that coordinate precision dominates drift, and the N-body paper finds 16-bit compute insufficient regardless. H2 needs a factorial design (position format × compute format × accumulation) to be tested fairly.
- **H3:** novel. Deep Positron is weak prior support, but those were small classification tasks.
