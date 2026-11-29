| NN operand format | accumulation | rel. force RMSE | drift seed 1 (eV/atom/ps) | geo-mean D_E (eV²/atom²/ps) | instability | D dev. |
|---|---|---|---|---|---|---|
| float32 | exact | 7.94e-07 | -1.1e-07 | 7.60e-10 (n=1) | - | +5.5% |
| float32 | native | 8.01e-07 | -2.4e-07 | 8.73e-10 (n=1) | - | -11.1% |
| bfloat16 | exact | 2.29e-03 | -5.6e-05 | 4.82e-09 (n=1) | - | +11.9% |
| bfloat16 | native | 7.18e-03 | 6.2e-05 | 4.76e-08 (n=5) | - | +3.8% |
| float16 | exact | 2.96e-04 | -7.2e-06 | 1.22e-09 (n=1) | 5.68 ps | - |
| float16 | native | 9.33e-04 | -7.2e-06 | 1.24e-09 (n=5) | - | -0.2% |
| posit16 es2 | exact | 1.61e-04 | -1.4e-06 | 9.18e-10 (n=1) | - | +16.7% |
| posit16 es2 | native | 5.62e-04 | -1.1e-05 | 1.40e-09 (n=1) | - | +18.3% |
| int8 (per-ch. W, static act.) | exact | 1.83e-02 | 4.9e-04 | 3.33e-07 (n=5) | - | +1.0% |
| MXINT8 | exact | 2.44e-02 | 7.8e-05 | 1.78e-07 (n=5) | - | +0.3% |
| MXINT8 | native | 2.44e-02 | 7.8e-05 | 1.87e-07 (n=1) | - | +0.3% |
| MXFP8 (E4M3) | exact | 4.83e-02 | 1.2e-03 | 1.97e-06 (n=5) | - | +13.0% |
| MXFP8 (E4M3) | native | 4.83e-02 | 7.0e-04 | 1.47e-06 (n=1) | - | +20.5% |
| FP8 E4M3 (unscaled) | exact | 4.14e-02 | 6.9e-04 | 1.01e-06 (n=5) | - | -7.5% |
| FP8 E4M3 (unscaled) | native | 1.02e-01 | 9.8e-03 | 3.45e-05 (n=1) | 5.18 ps | - |
| posit8 es0 | exact | 1.75e-01 | 7.8e-03 | 4.75e-05 (n=1) | 5.78 ps | - |
| posit8 es0 | native | 1.53e+00 | - | - | 0.02 ps | - |
| posit8 es1 | exact | 3.57e-02 | 6.0e-04 | 6.92e-07 (n=5) | - | -3.2% |
| posit8 es1 | native | 1.28e-01 | 1.4e-02 | 6.97e-05 (n=1) | 3.70 ps | - |
| posit8 es2 | exact | 4.38e-02 | 3.2e-04 | 1.24e-06 (n=5) | - | -0.6% |
| posit8 es2 | native | 1.14e-01 | 6.1e-03 | 4.02e-05 (n=1) | 5.70 ps | - |
| posit8 es0 + pow2 scale | exact | 5.20e-02 | 1.7e-03 | 2.73e-06 (n=1) | - | +18.6% |
| posit8 es0 + pow2 scale | native | 8.40e-02 | 9.6e-03 | 3.53e-05 (n=1) | 4.70 ps | - |
| posit8 es1 + pow2 scale | exact | 2.28e-02 | -2.0e-05 | 1.51e-07 (n=4) | - | +16.4% |
| posit8 es1 + pow2 scale | native | 6.57e-02 | 3.6e-03 | 1.08e-05 (n=1) | - | +14.3% |
| posit8 es2 + pow2 scale | exact | 4.07e-02 | 1.3e-04 | 6.74e-07 (n=5) | - | -1.5% |
| posit8 es2 + pow2 scale | native | 8.99e-02 | 5.1e-03 | 2.13e-05 (n=1) | 7.70 ps | - |
