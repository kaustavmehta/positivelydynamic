| set | pos | mode | compute | acc | NN | NN acc | drift eV/atom/ps | fluct eV/atom | t_instab ps | D Å²/ps | D dev | RDF rms dev |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grid | f32 | full | f32 | native |  |  | -3.8e-07 | 2.2e-05 | - | 0.415 | +7.8% | 1.4e-02 |
| grid | f64 | full | bf16 | native |  |  | 1.8e-03 | 1.8e-03 | - | 0.396 | +2.9% | 3.2e-02 |
| grid | f64 | full | bf16 | quire |  |  | 2.3e-03 | 1.7e-03 | - | 0.372 | -3.4% | 2.1e-02 |
| grid | f64 | full | f32 | native |  |  | -2.4e-07 | 2.3e-05 | - | 0.332 | -13.6% | 1.7e-02 |
| grid | f64 | full | f32 | quire |  |  | -2.9e-08 | 2.3e-05 | - | 0.361 | -6.3% | 1.9e-02 |
| grid | f64 | full | f64 | native |  |  | -3.8e-07 | 2.2e-05 | - | 0.354 | -8.0% | 1.4e-02 |
| grid | f64 | full | f64 | native |  |  | 1.5e-07 | 2.2e-05 | - | 0.416 | +8.2% | 1.4e-02 |
| grid | f64 | full | f64 | native |  |  | -1.6e-08 | 2.1e-05 | - | 0.390 | +1.3% | 1.3e-02 |
| grid | f64 | full | f64 | native |  |  | -7.1e-09 | 2.3e-05 | - | 0.372 | -3.4% | 1.0e-02 |
| grid | f64 | full | f64 | native |  |  | -2.8e-07 | 2.3e-05 | - | 0.392 | +1.9% | 1.2e-02 |
| grid | f64 | full | fp16 | native |  |  | 1.2e-04 | 1.0e-04 | - | 0.376 | -2.2% | 1.8e-02 |
| grid | f64 | full | fp16 | quire |  |  | -4.5e-05 | 1.7e-04 | - | 0.343 | -10.9% | 1.7e-02 |
| grid | f64 | quant | f32 | native | bf16 | exact | -5.6e-05 | 7.3e-05 | - | 0.418 | +8.7% | 2.1e-02 |
| grid | f64 | quant | f32 | native | bf16 | native | 6.2e-05 | 2.6e-04 | - | 0.388 | +0.8% | 1.7e-02 |
| grid | f64 | quant | f32 | native | bf16 | native | 1.6e-04 | 1.8e-04 | - | 0.378 | -1.8% | 1.6e-02 |
| grid | f64 | quant | f32 | native | f32 | exact | -1.1e-07 | 2.2e-05 | - | 0.395 | +2.5% | 1.7e-02 |
| grid | f64 | quant | f32 | native | f32 | native | -2.4e-07 | 2.3e-05 | - | 0.332 | -13.6% | 1.7e-02 |
| grid | f64 | quant | f32 | native | fp16 | exact | -2.8e-06 | 2.4e-05 | - | 0.443 | +15.1% | 8.9e-02 |
| grid | f64 | quant | f32 | native | fp16 | native | -7.2e-06 | 3.2e-05 | - | 0.373 | -3.0% | 1.7e-02 |
| grid | f64 | quant | f32 | native | fp16 | native | 2.7e-06 | 3.4e-05 | - | 0.436 | +13.3% | 2.0e-02 |
| grid | f64 | quant | f32 | native | fp8 | exact | 6.9e-04 | 1.1e-03 | - | 0.346 | -10.1% | 2.0e-02 |
| grid | f64 | quant | f32 | native | fp8 | exact | 7.3e-04 | 8.9e-04 | - | 0.428 | +11.2% | 1.9e-02 |
| grid | f64 | quant | f32 | native | fp8 | exact | 3.0e-04 | 9.5e-04 | - | 0.354 | -8.1% | 1.8e-02 |
| grid | f64 | quant | f32 | native | fp8 | native | 9.8e-03 | 3.8e-03 | 5.18 | - | - | - |
| grid | f64 | quant | f32 | native | int8 | exact | 4.9e-04 | 7.0e-04 | - | 0.377 | -1.9% | 1.9e-02 |
| grid | f64 | quant | f32 | native | int8 | exact | 1.1e-04 | 8.4e-04 | - | 0.441 | +14.5% | 1.8e-02 |
| grid | f64 | quant | f32 | native | int8 | exact | -4.2e-04 | 4.7e-04 | - | 0.479 | +24.4% | 1.7e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | exact | 1.2e-03 | 1.6e-03 | - | 0.422 | +9.8% | 1.8e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | exact | 6.6e-04 | 1.5e-03 | - | 0.400 | +4.0% | 1.8e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | exact | 3.9e-05 | 1.1e-03 | - | 0.341 | -11.5% | 1.8e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | native | 7.0e-04 | 1.3e-03 | - | 0.450 | +17.0% | 2.1e-02 |
| grid | f64 | quant | f32 | native | mxint8 | exact | 7.8e-05 | 4.5e-04 | - | 0.375 | -2.6% | 1.9e-02 |
| grid | f64 | quant | f32 | native | mxint8 | exact | 6.5e-05 | 3.5e-04 | - | 0.391 | +1.6% | 1.9e-02 |
| grid | f64 | quant | f32 | native | mxint8 | exact | -1.1e-04 | 5.1e-04 | - | 0.411 | +6.7% | 1.7e-02 |
| grid | f64 | quant | f32 | native | mxint8 | native | 7.8e-05 | 4.5e-04 | - | 0.375 | -2.6% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p16e2 | exact | -1.4e-06 | 2.4e-05 | - | 0.436 | +13.4% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p16e2 | native | -1.1e-05 | 3.1e-05 | - | 0.442 | +14.9% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p8e0 | exact | 7.8e-03 | 3.7e-03 | 5.78 | - | - | - |
| grid | f64 | quant | f32 | native | p8e0 | native | - | - | 0.02 | - | - | - |
| grid | f64 | quant | f32 | native | p8e0s | exact | 1.7e-03 | 1.0e-03 | - | 0.443 | +15.2% | 1.6e-02 |
| grid | f64 | quant | f32 | native | p8e0s | native | 9.6e-03 | 3.3e-03 | 4.70 | - | - | - |
| grid | f64 | quant | f32 | native | p8e1 | exact | 6.0e-04 | 6.9e-04 | - | 0.362 | -6.0% | 1.8e-02 |
| grid | f64 | quant | f32 | native | p8e1 | exact | 5.0e-04 | 8.2e-04 | - | 0.400 | +3.8% | 1.1e-01 |
| grid | f64 | quant | f32 | native | p8e1 | exact | -8.0e-05 | 6.9e-04 | - | 0.366 | -5.0% | 2.0e-02 |
| grid | f64 | quant | f32 | native | p8e1 | native | 1.4e-02 | 4.6e-03 | 3.70 | - | - | - |
| grid | f64 | quant | f32 | native | p8e1s | exact | -2.0e-05 | 4.5e-04 | - | 0.435 | +13.1% | 1.7e-02 |
| grid | f64 | quant | f32 | native | p8e1s | exact | 1.8e-04 | 5.1e-04 | - | 0.405 | +5.3% | 6.3e-02 |
| grid | f64 | quant | f32 | native | p8e1s | exact | 1.6e-08 | 4.7e-04 | - | 0.347 | -10.0% | 2.1e-02 |
| grid | f64 | quant | f32 | native | p8e1s | native | 3.6e-03 | 2.3e-03 | - | 0.427 | +11.0% | 2.6e-02 |
| grid | f64 | quant | f32 | native | p8e2 | exact | 3.2e-04 | 1.2e-03 | - | 0.372 | -3.4% | 2.1e-02 |
| grid | f64 | quant | f32 | native | p8e2 | exact | 5.1e-04 | 1.7e-03 | - | 0.395 | +2.6% | 2.1e-02 |
| grid | f64 | quant | f32 | native | p8e2 | exact | 1.1e-03 | 8.5e-04 | - | 0.454 | +18.0% | 2.2e-02 |
| grid | f64 | quant | f32 | native | p8e2 | native | 6.1e-03 | 4.6e-03 | 5.70 | - | - | - |
| grid | f64 | quant | f32 | native | p8e2s | exact | 1.3e-04 | 5.7e-04 | - | 0.368 | -4.3% | 1.7e-02 |
| grid | f64 | quant | f32 | native | p8e2s | exact | -9.3e-04 | 1.2e-03 | - | 0.435 | +13.0% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p8e2s | exact | 6.6e-04 | 8.0e-04 | - | 0.368 | -4.5% | 1.5e-02 |
| grid | f64 | quant | f32 | native | p8e2s | native | 5.1e-03 | 2.7e-03 | 7.70 | - | - | - |
| grid | f64 | full | p16e1 | native |  |  | -2.7e-06 | 7.9e-05 | - | 0.318 | -17.4% | 1.6e-02 |
| grid | f64 | full | p16e1 | quire |  |  | -1.0e-05 | 7.2e-05 | - | 0.353 | -8.3% | 2.1e-02 |
| grid | f64 | full | p16e2 | native |  |  | -2.2e-05 | 1.1e-04 | - | 0.397 | +3.3% | 1.6e-02 |
| grid | f64 | full | p16e2 | quire |  |  | -3.4e-05 | 1.4e-04 | - | 0.460 | +19.4% | 1.6e-02 |
| grid | f64 | full | p32e2 | native |  |  | -3.9e-07 | 2.2e-05 | - | 0.386 | +0.3% | 1.6e-02 |
| grid | f64 | full | p32e2 | quire |  |  | -6.9e-07 | 2.4e-05 | - | 0.399 | +3.6% | 1.4e-02 |
| grid | fix32 | full | p16e2 | quire |  |  | -2.0e-05 | 1.1e-04 | - | 0.407 | +5.8% | 1.8e-02 |
| grid | fix64 | full | f32 | native |  |  | 6.6e-08 | 2.3e-05 | - | 0.376 | -2.4% | 1.7e-02 |
| grid | fix64 | full | f64 | native |  |  | 7.3e-08 | 2.2e-05 | - | 0.361 | -6.1% | 1.3e-02 |
| grid | fix64 | full | p16e2 | native |  |  | -2.2e-05 | 1.1e-04 | - | 0.397 | +3.3% | 1.6e-02 |
| grid | fix64 | full | p16e2 | quire |  |  | -3.4e-05 | 1.4e-04 | - | 0.460 | +19.4% | 1.6e-02 |
