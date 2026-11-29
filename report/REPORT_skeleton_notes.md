# notes for report (working file, not the deliverable)

LJ grid key numbers (50 tau, seed 1):
- f64 ref drift |2e-7..5e-7| (5 replicas), fluct 1.2e-4 (integrator-dominated dt^2 shadow fluctuation)
- f32 everywhere: drift -5.9e-7, fluct 1.2e-4  -> indistinguishable from f64
- p32e2: indistinguishable from f64 (rel F err 4e-8 vs f32 6.6e-7: posit32 ~15x more accurate forces than f32)
- p16e1 (quire): rel F err 1.6e-3; drift 6.9e-7; fluct 3.1e-4
- p16e2 (quire): 2.8e-3; drift 4.1e-6; fluct 4.6e-4
- fp16 (quire): 5.6e-3; drift 8.1e-5; fluct 9.3e-4
- bf16: 4.3e-2; heats by 0.05 eps/atom by ~15-25 tau (threshold "instability")
- posit8 any es: rel F err 0.36-0.8, blow-up within 0.1-0.3 tau
- store-only trap: fp16 3.2e-3 vs 5.7e-3; bf16 2.5e-2 vs 4.4e-2 and survives 49.9 tau vs 14.7; p16e2 1.6e-3 vs 2.9e-3
- quire vs native: force RMSE barely changes (p16e2 2.9e-3 -> 2.8e-3) but drift 3.5e-5 -> 4.1e-6 (single seed; replicas pending)
- fix64 accumulation == quire to the bit for 16-bit forces (grid 2^-32 << format ulp)
- f64 pos and fix64 pos trajectories identical to 1e-12 for p16 forces (force quantization shields)
- reversibility: fixed point: bitwise 0 for all 28 runs, any force format; f64 pos + quantized forces: 3e-15 at N=1000, diverges by N=10000 (f32 forces) ; f64 forces diverge by N=3000
- D within +-13% (reference replica 2 sigma = +-16%) for all stable configs

MLIP force (nve_liquid, rel to f64 MLIP): f32 8e-7, p32 5e-8, p16e1 2.2e-3, p16e2 4.1e-3, fp16 7.4e-3, bf16 5.3e-2 ; model error vs EMT 2.7% rel (0.026 eV/A)
8-bit NN: int8 1.8e-2, p8e1s 2.3e-2, mxint8 2.4e-2, p8e1 3.6e-2, p8e2s 4.1e-2, fp8 4.1e-2, p8e2 4.4e-2, mxfp8 4.8e-2, p8e0s 5.2e-2, p8e0 1.75e-1
 native accumulation: posit8 3-9x worse; bf16/fp16/p16 NN 3x worse; MX: native==exact
