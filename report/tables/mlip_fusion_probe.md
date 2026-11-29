| scheme | runs (10 ps) | simulated ps | fusion events | rate per ns | 95% CI per ns |
|---|---|---|---|---|---|
| float64 (whole pipeline) | 60 | 600 | 1 | 1.7 | 0.0 – 9.3 |
| int8 network | 60 | 584 | 5 | 8.6 | 2.8 – 20.0 |
| MXINT8 network | 60 | 576 | 5 | 8.7 | 2.8 – 20.3 |
| 8-bit networks pooled vs float64 |  | 1160 vs 600 | 10 vs 1 | 8.6 vs 1.7 | one-sided conditional binomial p = 0.068 |
