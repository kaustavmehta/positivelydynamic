| NN operand format | accumulation | rel. force RMSE | drift seed 1 (eV/atom/ps) | geo-mean D_E (eV²/atom²/ps) | instability | D dev. |
|---|---|---|---|---|---|---|
| float32 | exact | 7.94e-07 | -1.1e-07 | 7.60e-10 (n=1) | - | +2.5% |
| float32 | native | 8.01e-07 | -2.4e-07 | 8.73e-10 (n=1) | - | -13.6% |
| bfloat16 | exact | 2.29e-03 | -5.6e-05 | 4.82e-09 (n=1) | - | +8.7% |
| bfloat16 | native | 7.18e-03 | 6.2e-05 | 4.79e-08 (n=2) | - | +0.8% |
| float16 | exact | 2.96e-04 | -2.8e-06 | 8.04e-10 (n=1) | - | +15.1% |
| float16 | native | 9.33e-04 | -7.2e-06 | 1.33e-09 (n=2) | - | -3.0% |
| posit16 es2 | exact | 1.61e-04 | -1.4e-06 | 9.18e-10 (n=1) | - | +13.4% |
| posit16 es2 | native | 5.62e-04 | -1.1e-05 | 1.40e-09 (n=1) | - | +14.9% |
| int8 (per-ch. W, static act.) | exact | 1.83e-02 | 4.9e-04 | 3.62e-07 (n=3) | - | -1.9% |
| MXINT8 | exact | 2.44e-02 | 7.8e-05 | 1.75e-07 (n=3) | - | -2.6% |
| MXINT8 | native | 2.44e-02 | 7.8e-05 | 1.87e-07 (n=1) | - | -2.6% |
| MXFP8 (E4M3) | exact | 4.83e-02 | 1.2e-03 | 1.83e-06 (n=3) | - | +9.8% |
| MXFP8 (E4M3) | native | 4.83e-02 | 7.0e-04 | 1.47e-06 (n=1) | - | +17.0% |
| FP8 E4M3 (unscaled) | exact | 4.14e-02 | 6.9e-04 | 9.90e-07 (n=3) | - | -10.1% |
| FP8 E4M3 (unscaled) | native | 1.02e-01 | 9.8e-03 | - | 5.18 ps | - |
| posit8 es0 | exact | 1.75e-01 | 7.8e-03 | - | 5.78 ps | - |
| posit8 es0 | native | 1.53e+00 | - | - | 0.02 ps | - |
| posit8 es1 | exact | 3.57e-02 | 6.0e-04 | 7.31e-07 (n=3) | - | -6.0% |
| posit8 es1 | native | 1.28e-01 | 1.4e-02 | - | 3.70 ps | - |
| posit8 es2 | exact | 4.38e-02 | 3.2e-04 | 1.43e-06 (n=3) | - | -3.4% |
| posit8 es2 | native | 1.14e-01 | 6.1e-03 | - | 5.70 ps | - |
| posit8 es0 + pow2 scale | exact | 5.20e-02 | 1.7e-03 | 2.73e-06 (n=1) | - | +15.2% |
| posit8 es0 + pow2 scale | native | 8.40e-02 | 9.6e-03 | - | 4.70 ps | - |
| posit8 es1 + pow2 scale | exact | 2.28e-02 | -2.0e-05 | 1.88e-07 (n=3) | - | +13.1% |
| posit8 es1 + pow2 scale | native | 6.57e-02 | 3.6e-03 | 1.08e-05 (n=1) | - | +11.0% |
| posit8 es2 + pow2 scale | exact | 4.07e-02 | 1.3e-04 | 8.03e-07 (n=3) | - | -4.3% |
| posit8 es2 + pow2 scale | native | 8.99e-02 | 5.1e-03 | - | 7.70 ps | - |
