| snapshot set | mode | format | acc | rel. RMSE vs f64 MLIP | RMSE vs EMT (eV/Å) |
|---|---|---|---|---|---|
| emt_test | full | f64 | native | 2.66e-15 | 2.629e-02 |
| emt_test | full | f32 | native | 7.97e-07 | 2.629e-02 |
| emt_test | full | f32 | quire | 7.69e-07 | 2.629e-02 |
| emt_test | full | f32 | fix64 | 7.70e-07 | 2.629e-02 |
| emt_test | full | bf16 | native | 5.57e-02 | 6.155e-02 |
| emt_test | full | bf16 | quire | 5.36e-02 | 5.934e-02 |
| emt_test | full | bf16 | fix64 | 5.36e-02 | 5.934e-02 |
| emt_test | full | fp16 | native | 6.99e-03 | 2.745e-02 |
| emt_test | full | fp16 | quire | 6.84e-03 | 2.697e-02 |
| emt_test | full | fp16 | fix64 | 6.84e-03 | 2.697e-02 |
| emt_test | full | p32e2 | native | 5.41e-08 | 2.629e-02 |
| emt_test | full | p32e2 | quire | 5.17e-08 | 2.629e-02 |
| emt_test | full | p32e2 | fix64 | 5.18e-08 | 2.629e-02 |
| emt_test | full | p16e2 | native | 3.94e-03 | 2.720e-02 |
| emt_test | full | p16e2 | quire | 3.75e-03 | 2.712e-02 |
| emt_test | full | p16e2 | fix64 | 3.75e-03 | 2.712e-02 |
| emt_test | full | p16e1 | native | 2.34e-03 | 2.621e-02 |
| emt_test | full | p16e1 | quire | 2.19e-03 | 2.628e-02 |
| emt_test | full | p16e1 | fix64 | 2.19e-03 | 2.628e-02 |
| emt_test | quant | NN f32 | exact | 7.92e-07 | 2.629e-02 |
| emt_test | quant | NN f32 | native | 7.97e-07 | 2.629e-02 |
| emt_test | quant | NN bf16 | exact | 2.53e-03 | 2.720e-02 |
| emt_test | quant | NN bf16 | native | 6.90e-03 | 2.820e-02 |
| emt_test | quant | NN fp16 | exact | 2.89e-04 | 2.634e-02 |
| emt_test | quant | NN fp16 | native | 8.65e-04 | 2.634e-02 |
| emt_test | quant | NN p16e2 | exact | 1.66e-04 | 2.624e-02 |
| emt_test | quant | NN p16e2 | native | 5.84e-04 | 2.627e-02 |
| emt_test | quant | NN int8 | exact | 1.82e-02 | 2.945e-02 |
| emt_test | quant | NN mxint8 | exact | 2.57e-02 | 3.852e-02 |
| emt_test | quant | NN mxint8 | native | 2.57e-02 | 3.852e-02 |
| emt_test | quant | NN mxfp8 | exact | 5.56e-02 | 5.453e-02 |
| emt_test | quant | NN mxfp8 | native | 5.56e-02 | 5.453e-02 |
| emt_test | quant | NN fp8 | exact | 4.02e-02 | 4.369e-02 |
| emt_test | quant | NN fp8 | native | 9.52e-02 | 9.432e-02 |
| emt_test | quant | NN p8e0 | exact | 1.66e-01 | 1.623e-01 |
| emt_test | quant | NN p8e0 | native | 1.87e+00 | 1.807e+00 |
| emt_test | quant | NN p8e1 | exact | 2.91e-02 | 3.666e-02 |
| emt_test | quant | NN p8e1 | native | 1.31e-01 | 1.294e-01 |
| emt_test | quant | NN p8e2 | exact | 4.46e-02 | 4.725e-02 |
| emt_test | quant | NN p8e2 | native | 1.14e-01 | 1.109e-01 |
| emt_test | quant | NN p8e0s | exact | 4.70e-02 | 5.293e-02 |
| emt_test | quant | NN p8e0s | native | 8.51e-02 | 8.383e-02 |
| emt_test | quant | NN p8e1s | exact | 2.28e-02 | 3.062e-02 |
| emt_test | quant | NN p8e1s | native | 5.94e-02 | 6.075e-02 |
| emt_test | quant | NN p8e2s | exact | 3.96e-02 | 4.283e-02 |
| emt_test | quant | NN p8e2s | native | 8.69e-02 | 8.612e-02 |
| nve_liquid | full | f64 | native | 2.46e-15 | - |
| nve_liquid | full | f32 | native | 8.01e-07 | - |
| nve_liquid | full | f32 | quire | 7.62e-07 | - |
| nve_liquid | full | f32 | fix64 | 7.60e-07 | - |
| nve_liquid | full | bf16 | native | 5.44e-02 | - |
| nve_liquid | full | bf16 | quire | 5.32e-02 | - |
| nve_liquid | full | bf16 | fix64 | 5.32e-02 | - |
| nve_liquid | full | fp16 | native | 7.73e-03 | - |
| nve_liquid | full | fp16 | quire | 7.41e-03 | - |
| nve_liquid | full | fp16 | fix64 | 7.41e-03 | - |
| nve_liquid | full | p32e2 | native | 5.35e-08 | - |
| nve_liquid | full | p32e2 | quire | 5.20e-08 | - |
| nve_liquid | full | p32e2 | fix64 | 5.22e-08 | - |
| nve_liquid | full | p16e2 | native | 4.36e-03 | - |
| nve_liquid | full | p16e2 | quire | 4.13e-03 | - |
| nve_liquid | full | p16e2 | fix64 | 4.13e-03 | - |
| nve_liquid | full | p16e1 | native | 2.29e-03 | - |
| nve_liquid | full | p16e1 | quire | 2.18e-03 | - |
| nve_liquid | full | p16e1 | fix64 | 2.18e-03 | - |
| nve_liquid | quant | NN f32 | exact | 7.94e-07 | - |
| nve_liquid | quant | NN f32 | native | 8.01e-07 | - |
| nve_liquid | quant | NN bf16 | exact | 2.29e-03 | - |
| nve_liquid | quant | NN bf16 | native | 7.18e-03 | - |
| nve_liquid | quant | NN fp16 | exact | 2.96e-04 | - |
| nve_liquid | quant | NN fp16 | native | 9.33e-04 | - |
| nve_liquid | quant | NN p16e2 | exact | 1.61e-04 | - |
| nve_liquid | quant | NN p16e2 | native | 5.62e-04 | - |
| nve_liquid | quant | NN int8 | exact | 1.83e-02 | - |
| nve_liquid | quant | NN mxint8 | exact | 2.44e-02 | - |
| nve_liquid | quant | NN mxint8 | native | 2.44e-02 | - |
| nve_liquid | quant | NN mxfp8 | exact | 4.83e-02 | - |
| nve_liquid | quant | NN mxfp8 | native | 4.83e-02 | - |
| nve_liquid | quant | NN fp8 | exact | 4.14e-02 | - |
| nve_liquid | quant | NN fp8 | native | 1.02e-01 | - |
| nve_liquid | quant | NN p8e0 | exact | 1.75e-01 | - |
| nve_liquid | quant | NN p8e0 | native | 1.53e+00 | - |
| nve_liquid | quant | NN p8e1 | exact | 3.57e-02 | - |
| nve_liquid | quant | NN p8e1 | native | 1.28e-01 | - |
| nve_liquid | quant | NN p8e2 | exact | 4.38e-02 | - |
| nve_liquid | quant | NN p8e2 | native | 1.14e-01 | - |
| nve_liquid | quant | NN p8e0s | exact | 5.20e-02 | - |
| nve_liquid | quant | NN p8e0s | native | 8.40e-02 | - |
| nve_liquid | quant | NN p8e1s | exact | 2.28e-02 | - |
| nve_liquid | quant | NN p8e1s | native | 6.57e-02 | - |
| nve_liquid | quant | NN p8e2s | exact | 4.07e-02 | - |
| nve_liquid | quant | NN p8e2s | native | 8.99e-02 | - |
