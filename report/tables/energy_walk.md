| system | configuration | α (ΔE_rms ∝ lag^α) | D_E = ⟨ΔE²⟩/2t per atom |
|---|---|---|---|
| lj | float64 | 0.01 | 4.89e-09 |
| lj | float32 everywhere | 0.02 | 4.56e-09 |
| lj | float16 + quire | 0.45 | 1.45e-07 |
| lj | posit16 es2 native | 0.47 | 6.23e-08 |
| lj | posit16 es2 + quire | 0.34 | 3.15e-08 |
| lj | posit16 es1 + quire | 0.35 | 1.40e-08 |
| lj | posit16 es2 + quire, fixed64 pos, 250 τ | 0.56 | 3.85e-08 |
| lj | float32 everywhere, 250 τ | 0.01 | 8.87e-10 |
| mlip | float64 | 0.01 | 7.67e-10 |
| mlip | float32 | 0.00 | 8.73e-10 |
| mlip | posit16 es2 + quire | 0.52 | 1.14e-08 |
| mlip | posit16 es1 + quire | 0.29 | 3.73e-09 |
| mlip | int8 network | 0.60 | 4.14e-07 |
| mlip | scaled posit8 es1 network + quire | 0.42 | 1.65e-07 |
| mlip | posit16 es2 + quire, fixed64 pos, 30 ps | 0.72 | 1.60e-08 |
