| NN format | MAC NAND2-eq | rel. force RMSE | D_E (geo-mean) | unstable in any replica |
|---|---|---|---|---|
| MXINT8 (per element) | 704 | 2.44e-02 | - | yes |
| MXFP8 (per element) | 761 | 4.83e-02 | 1.97e-06 | no |
| int8 + int32 acc | 859 | 1.83e-02 | 3.33e-07 | no |
| FP8 E4M3, native | 935 | 1.02e-01 | - | yes |
| posit8 es2, native | 1435 | 1.14e-01 | - | yes |
| scaled posit8 es2, native | 1435 | 8.99e-02 | - | yes |
| posit8 es0, native | 1605 | 1.53e+00 | - | yes |
| bfloat16, native | 2190 | 7.18e-03 | 4.76e-08 | no |
| posit8 es2 + quire | 2621 | 4.38e-02 | 1.24e-06 | no |
| scaled posit8 es2 + quire | 2621 | 4.07e-02 | 6.74e-07 | no |
| float16, native | 2953 | 9.33e-04 | 1.24e-09 | no |
| float32, native | 9402 | 8.01e-07 | 8.73e-10 | no |
