| numerics group | runs | simulated ps (to first failure) | fusion events | rate per ns | runs that fused |
|---|---|---|---|---|---|
| network 16-bit (bf16/fp16/posit16) | 14 | 136 | 1 | 7 | nn-fp16__exact |
| network 8-bit, exact accumulation | 45 | 484 | 5 | 10 | nn-mxint8__exact__p101, nn-mxint8__exact__p103, nn-p8e1__exact__p101, nn-p8e1s__exact__p101, long__f64__nn-mxint8__exact__n15000 |
| network 8-bit, native accumulation | 9 | 57 | 0 | 0 (95% upper bound 53) |  |
| network ≥32-bit | 2 | 20 | 0 | 0 (95% upper bound 150) |  |
| whole pipeline 16-bit | 31 | 243 | 2 | 8 | bf16__native, long__fix64__p16e2__native__n15000 |
| whole pipeline ≥32-bit (f64/f32/posit32) | 18 | 220 | 0 | 0 (95% upper bound 14) |  |
