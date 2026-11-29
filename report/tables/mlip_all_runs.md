| set | pos | mode | compute | acc | NN | NN acc | drift eV/atom/ps | fluct eV/atom | t_instab ps | D Å²/ps | D dev | RDF rms dev |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grid | f32 | full | f32 | native |  |  | -3.8e-07 | 2.2e-05 | - | 0.415 | +11.0% | 1.2e-02 |
| grid | f64 | full | bf16 | native |  |  | 2.5e-03 | 9.3e-04 | 7.04 | - | - | - |
| grid | f64 | full | bf16 | quire |  |  | 2.3e-03 | 1.7e-03 | - | 0.372 | -0.5% | 2.1e-02 |
| grid | f64 | full | f32 | native |  |  | -2.4e-07 | 2.3e-05 | - | 0.332 | -11.1% | 1.7e-02 |
| grid | f64 | full | f32 | quire |  |  | -2.9e-08 | 2.3e-05 | - | 0.361 | -3.6% | 1.8e-02 |
| grid | f64 | full | f64 | native |  |  | -3.8e-07 | 2.2e-05 | - | 0.354 | -5.3% | 1.5e-02 |
| grid | f64 | full | f64 | native |  |  | 1.5e-07 | 2.2e-05 | - | 0.416 | +11.3% | 1.4e-02 |
| grid | f64 | full | f64 | native |  |  | -4.0e-07 | 2.3e-05 | - | 0.378 | +1.1% | 1.6e-02 |
| grid | f64 | full | f64 | native |  |  | -1.9e-07 | 2.3e-05 | - | 0.352 | -5.8% | 1.7e-02 |
| grid | f64 | full | f64 | native |  |  | -1.4e-07 | 2.4e-05 | - | 0.371 | -0.8% | 1.9e-02 |
| grid | f64 | full | f64 | native |  |  | -2.9e-07 | 2.3e-05 | - | 0.339 | -9.3% | 1.4e-02 |
| grid | f64 | full | f64 | native |  |  | -1.6e-08 | 2.1e-05 | - | 0.390 | +4.3% | 1.3e-02 |
| grid | f64 | full | f64 | native |  |  | -7.1e-09 | 2.3e-05 | - | 0.372 | -0.5% | 1.1e-02 |
| grid | f64 | full | f64 | native |  |  | -2.8e-07 | 2.3e-05 | - | 0.392 | +4.9% | 1.3e-02 |
| grid | f64 | full | fp16 | native |  |  | 1.2e-04 | 1.0e-04 | - | 0.376 | +0.7% | 1.8e-02 |
| grid | f64 | full | fp16 | quire |  |  | -4.5e-05 | 1.7e-04 | - | 0.343 | -8.2% | 1.5e-02 |
| grid | f64 | quant | f32 | native | bf16 | exact | -5.6e-05 | 7.3e-05 | - | 0.418 | +11.9% | 2.1e-02 |
| grid | f64 | quant | f32 | native | bf16 | native | 6.2e-05 | 2.6e-04 | - | 0.388 | +3.8% | 1.6e-02 |
| grid | f64 | quant | f32 | native | bf16 | native | 1.6e-04 | 1.8e-04 | - | 0.378 | +1.1% | 1.5e-02 |
| grid | f64 | quant | f32 | native | bf16 | native | -9.7e-06 | 2.4e-04 | - | 0.415 | +10.9% | 1.4e-02 |
| grid | f64 | quant | f32 | native | bf16 | native | -2.9e-05 | 2.6e-04 | - | 0.418 | +11.7% | 2.2e-02 |
| grid | f64 | quant | f32 | native | bf16 | native | 7.9e-05 | 2.3e-04 | - | 0.343 | -8.3% | 1.7e-02 |
| grid | f64 | quant | f32 | native | f32 | exact | -1.1e-07 | 2.2e-05 | - | 0.395 | +5.5% | 1.8e-02 |
| grid | f64 | quant | f32 | native | f32 | native | -2.4e-07 | 2.3e-05 | - | 0.332 | -11.1% | 1.7e-02 |
| grid | f64 | quant | f32 | native | fp16 | exact | -7.2e-06 | 2.0e-05 | 5.68 | - | - | - |
| grid | f64 | quant | f32 | native | fp16 | native | -7.2e-06 | 3.2e-05 | - | 0.373 | -0.2% | 1.6e-02 |
| grid | f64 | quant | f32 | native | fp16 | native | 2.7e-06 | 3.4e-05 | - | 0.436 | +16.6% | 2.0e-02 |
| grid | f64 | quant | f32 | native | fp16 | native | 1.0e-05 | 3.0e-05 | - | 0.344 | -7.9% | 1.6e-02 |
| grid | f64 | quant | f32 | native | fp16 | native | -9.9e-06 | 3.5e-05 | - | 0.391 | +4.6% | 1.8e-02 |
| grid | f64 | quant | f32 | native | fp16 | native | -1.8e-06 | 3.2e-05 | - | 0.364 | -2.7% | 1.6e-02 |
| grid | f64 | quant | f32 | native | fp8 | exact | 6.9e-04 | 1.1e-03 | - | 0.346 | -7.5% | 1.9e-02 |
| grid | f64 | quant | f32 | native | fp8 | exact | 7.3e-04 | 8.9e-04 | - | 0.428 | +14.4% | 1.8e-02 |
| grid | f64 | quant | f32 | native | fp8 | exact | 3.0e-04 | 9.5e-04 | - | 0.354 | -5.3% | 1.7e-02 |
| grid | f64 | quant | f32 | native | fp8 | exact | 1.0e-03 | 6.6e-04 | - | 0.405 | +8.2% | 2.0e-02 |
| grid | f64 | quant | f32 | native | fp8 | exact | 8.4e-04 | 8.1e-04 | - | 0.388 | +3.7% | 2.0e-02 |
| grid | f64 | quant | f32 | native | fp8 | native | 9.8e-03 | 3.8e-03 | 5.18 | - | - | - |
| grid | f64 | quant | f32 | native | int8 | exact | 4.9e-04 | 7.0e-04 | - | 0.377 | +1.0% | 1.9e-02 |
| grid | f64 | quant | f32 | native | int8 | exact | 1.1e-04 | 8.4e-04 | - | 0.441 | +17.9% | 1.8e-02 |
| grid | f64 | quant | f32 | native | int8 | exact | -4.2e-04 | 4.7e-04 | - | 0.479 | +28.1% | 1.6e-02 |
| grid | f64 | quant | f32 | native | int8 | exact | 1.8e-05 | 7.3e-04 | - | 0.404 | +8.0% | 1.8e-02 |
| grid | f64 | quant | f32 | native | int8 | exact | 1.1e-04 | 6.2e-04 | - | 0.438 | +17.2% | 1.7e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | exact | 1.2e-03 | 1.6e-03 | - | 0.422 | +13.0% | 1.7e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | exact | 6.6e-04 | 1.5e-03 | - | 0.400 | +7.0% | 1.8e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | exact | 3.9e-05 | 1.1e-03 | - | 0.341 | -8.9% | 1.7e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | exact | 1.4e-03 | 1.1e-03 | - | 0.439 | +17.5% | 2.0e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | exact | 1.3e-03 | 1.1e-03 | - | 0.414 | +10.9% | 1.7e-02 |
| grid | f64 | quant | f32 | native | mxfp8 | native | 7.0e-04 | 1.3e-03 | - | 0.450 | +20.5% | 2.0e-02 |
| grid | f64 | quant | f32 | native | mxint8 | exact | 7.8e-05 | 4.5e-04 | - | 0.375 | +0.3% | 1.9e-02 |
| grid | f64 | quant | f32 | native | mxint8 | exact | 5.3e-05 | 3.5e-04 | 9.06 | - | - | - |
| grid | f64 | quant | f32 | native | mxint8 | exact | -1.1e-04 | 5.1e-04 | - | 0.411 | +9.8% | 1.7e-02 |
| grid | f64 | quant | f32 | native | mxint8 | exact | 2.2e-05 | 2.8e-04 | 5.34 | - | - | - |
| grid | f64 | quant | f32 | native | mxint8 | exact | 1.0e-04 | 2.9e-04 | - | 0.400 | +7.1% | 1.5e-02 |
| grid | f64 | quant | f32 | native | mxint8 | native | 7.8e-05 | 4.5e-04 | - | 0.375 | +0.3% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p16e2 | exact | -1.4e-06 | 2.4e-05 | - | 0.436 | +16.7% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p16e2 | native | -1.1e-05 | 3.1e-05 | - | 0.442 | +18.3% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p8e0 | exact | 7.8e-03 | 3.7e-03 | 5.78 | - | - | - |
| grid | f64 | quant | f32 | native | p8e0 | native | - | - | 0.02 | - | - | - |
| grid | f64 | quant | f32 | native | p8e0s | exact | 1.7e-03 | 1.0e-03 | - | 0.443 | +18.6% | 1.6e-02 |
| grid | f64 | quant | f32 | native | p8e0s | native | 9.6e-03 | 3.3e-03 | 4.70 | - | - | - |
| grid | f64 | quant | f32 | native | p8e1 | exact | 6.0e-04 | 6.9e-04 | - | 0.362 | -3.2% | 1.8e-02 |
| grid | f64 | quant | f32 | native | p8e1 | exact | 9.0e-04 | 6.5e-04 | 4.80 | - | - | - |
| grid | f64 | quant | f32 | native | p8e1 | exact | -8.0e-05 | 6.9e-04 | - | 0.366 | -2.2% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p8e1 | exact | 3.2e-04 | 7.7e-04 | - | 0.342 | -8.6% | 1.7e-02 |
| grid | f64 | quant | f32 | native | p8e1 | exact | -1.3e-04 | 6.1e-04 | - | 0.396 | +5.9% | 2.0e-02 |
| grid | f64 | quant | f32 | native | p8e1 | native | 1.4e-02 | 4.6e-03 | 3.70 | - | - | - |
| grid | f64 | quant | f32 | native | p8e1s | exact | -2.0e-05 | 4.5e-04 | - | 0.435 | +16.4% | 1.7e-02 |
| grid | f64 | quant | f32 | native | p8e1s | exact | 5.4e-04 | 2.1e-04 | 1.32 | - | - | - |
| grid | f64 | quant | f32 | native | p8e1s | exact | 1.6e-08 | 4.7e-04 | - | 0.347 | -7.3% | 2.0e-02 |
| grid | f64 | quant | f32 | native | p8e1s | exact | -1.4e-04 | 3.2e-04 | - | 0.407 | +8.7% | 1.7e-02 |
| grid | f64 | quant | f32 | native | p8e1s | exact | -2.3e-04 | 2.6e-04 | - | 0.446 | +19.3% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p8e1s | native | 3.6e-03 | 2.3e-03 | - | 0.427 | +14.3% | 2.5e-02 |
| grid | f64 | quant | f32 | native | p8e2 | exact | 3.2e-04 | 1.2e-03 | - | 0.372 | -0.6% | 2.0e-02 |
| grid | f64 | quant | f32 | native | p8e2 | exact | 5.1e-04 | 1.7e-03 | - | 0.395 | +5.6% | 2.0e-02 |
| grid | f64 | quant | f32 | native | p8e2 | exact | 1.1e-03 | 8.5e-04 | - | 0.454 | +21.5% | 2.1e-02 |
| grid | f64 | quant | f32 | native | p8e2 | exact | 7.1e-04 | 1.0e-03 | - | 0.387 | +3.4% | 1.8e-02 |
| grid | f64 | quant | f32 | native | p8e2 | exact | 1.3e-04 | 1.0e-03 | - | 0.362 | -3.3% | 1.6e-02 |
| grid | f64 | quant | f32 | native | p8e2 | native | 6.1e-03 | 4.6e-03 | 5.70 | - | - | - |
| grid | f64 | quant | f32 | native | p8e2s | exact | 1.3e-04 | 5.7e-04 | - | 0.368 | -1.5% | 1.6e-02 |
| grid | f64 | quant | f32 | native | p8e2s | exact | -9.3e-04 | 1.2e-03 | - | 0.435 | +16.3% | 1.9e-02 |
| grid | f64 | quant | f32 | native | p8e2s | exact | 6.6e-04 | 8.0e-04 | - | 0.368 | -1.7% | 1.5e-02 |
| grid | f64 | quant | f32 | native | p8e2s | exact | 1.5e-04 | 5.8e-04 | - | 0.412 | +10.2% | 1.3e-02 |
| grid | f64 | quant | f32 | native | p8e2s | exact | 1.8e-04 | 6.9e-04 | - | 0.380 | +1.6% | 1.6e-02 |
| grid | f64 | quant | f32 | native | p8e2s | native | 5.1e-03 | 2.7e-03 | 7.70 | - | - | - |
| grid | f64 | full | p16e1 | native |  |  | -2.7e-06 | 7.9e-05 | - | 0.318 | -15.0% | 1.6e-02 |
| grid | f64 | full | p16e1 | quire |  |  | -1.0e-05 | 7.2e-05 | - | 0.353 | -5.6% | 2.0e-02 |
| grid | f64 | full | p16e2 | native |  |  | -2.2e-05 | 1.1e-04 | - | 0.397 | +6.3% | 1.4e-02 |
| grid | f64 | full | p16e2 | quire |  |  | -3.4e-05 | 1.4e-04 | - | 0.460 | +22.9% | 1.6e-02 |
| grid | f64 | full | p32e2 | native |  |  | -3.9e-07 | 2.2e-05 | - | 0.386 | +3.3% | 1.7e-02 |
| grid | f64 | full | p32e2 | quire |  |  | -6.9e-07 | 2.4e-05 | - | 0.399 | +6.7% | 1.5e-02 |
| grid | fix32 | full | p16e2 | quire |  |  | -2.0e-05 | 1.1e-04 | - | 0.407 | +8.9% | 1.7e-02 |
| grid | fix64 | full | f32 | native |  |  | 6.6e-08 | 2.3e-05 | - | 0.376 | +0.5% | 1.7e-02 |
| grid | fix64 | full | f64 | native |  |  | 7.3e-08 | 2.2e-05 | - | 0.361 | -3.3% | 1.3e-02 |
| grid | fix64 | full | p16e2 | native |  |  | -2.2e-05 | 1.1e-04 | - | 0.397 | +6.3% | 1.4e-02 |
| grid | fix64 | full | p16e2 | quire |  |  | -3.4e-05 | 1.4e-04 | - | 0.460 | +22.9% | 1.6e-02 |
| long | f32 | full | f32 | native |  |  | -2.6e-08 | 2.2e-05 | - | 0.402 | +7.5% | 1.8e-02 |
| long | f64 | full | f64 | native |  |  | 5.0e-08 | 2.2e-05 | - | 0.438 | +17.2% | 1.5e-02 |
| long | f64 | quant | f32 | native | int8 | exact | 8.9e-05 | 1.2e-03 | - | 0.342 | -8.6% | 1.7e-02 |
| long | f64 | quant | f32 | native | mxint8 | exact | -3.5e-05 | 4.9e-04 | 28.00 | - | - | - |
| long | f64 | quant | f32 | native | p8e1s | exact | -2.3e-05 | 5.5e-04 | - | 0.410 | +9.6% | 1.5e-02 |
| long | fix64 | full | p16e2 | native |  |  | -1.4e-05 | 9.7e-05 | 15.95 | - | - | - |
| long | fix64 | full | p16e2 | quire |  |  | 7.2e-05 | 2.6e-04 | - | 0.454 | +21.5% | 1.8e-02 |
| probe | f64 | full | f64 | native |  |  | 1.7e-07 | 2.3e-05 | - | 0.431 | +15.3% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | -1.1e-07 | 2.4e-05 | - | 0.419 | +12.1% | 1.5e-02 |
| probe | f64 | full | f64 | native |  |  | -6.5e-07 | 2.2e-05 | - | 0.359 | -4.0% | 1.8e-02 |
| probe | f64 | full | f64 | native |  |  | 4.1e-08 | 2.2e-05 | - | 0.346 | -7.5% | 2.0e-02 |
| probe | f64 | full | f64 | native |  |  | -4.5e-08 | 2.1e-05 | - | 0.367 | -2.0% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | 1.4e-07 | 2.1e-05 | - | 0.405 | +8.3% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | -1.3e-07 | 2.1e-05 | 9.94 | - | - | - |
| probe | f64 | full | f64 | native |  |  | 1.9e-07 | 2.2e-05 | - | 0.383 | +2.5% | 1.4e-02 |
| probe | f64 | full | f64 | native |  |  | -2.8e-07 | 2.3e-05 | - | 0.391 | +4.7% | 1.8e-02 |
| probe | f64 | full | f64 | native |  |  | -1.4e-07 | 2.2e-05 | - | 0.410 | +9.5% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | 5.8e-08 | 2.3e-05 | - | 0.420 | +12.3% | 2.0e-02 |
| probe | f64 | full | f64 | native |  |  | 2.6e-08 | 2.4e-05 | - | 0.453 | +21.2% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -1.3e-07 | 2.4e-05 | - | 0.414 | +10.7% | 1.5e-02 |
| probe | f64 | full | f64 | native |  |  | -3.2e-07 | 2.3e-05 | - | 0.405 | +8.4% | 1.8e-02 |
| probe | f64 | full | f64 | native |  |  | -3.9e-07 | 2.2e-05 | - | 0.355 | -5.1% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -3.6e-08 | 2.3e-05 | - | 0.420 | +12.5% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | 1.4e-07 | 2.3e-05 | - | 0.357 | -4.5% | 1.5e-02 |
| probe | f64 | full | f64 | native |  |  | 2.8e-07 | 2.3e-05 | - | 0.364 | -2.5% | 2.1e-02 |
| probe | f64 | full | f64 | native |  |  | 1.1e-07 | 2.1e-05 | - | 0.441 | +18.1% | 1.5e-02 |
| probe | f64 | full | f64 | native |  |  | -5.7e-07 | 2.3e-05 | - | 0.407 | +8.9% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | -4.7e-08 | 2.3e-05 | - | 0.357 | -4.4% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | -1.2e-07 | 2.3e-05 | - | 0.431 | +15.3% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -3.5e-07 | 2.4e-05 | - | 0.360 | -3.8% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -3.1e-07 | 2.2e-05 | - | 0.395 | +5.7% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -3.3e-07 | 2.3e-05 | - | 0.341 | -8.9% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | 2.0e-07 | 2.2e-05 | - | 0.396 | +6.0% | 1.5e-02 |
| probe | f64 | full | f64 | native |  |  | -3.2e-07 | 2.3e-05 | - | 0.407 | +8.9% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -2.0e-08 | 2.1e-05 | - | 0.406 | +8.7% | 2.0e-02 |
| probe | f64 | full | f64 | native |  |  | 6.2e-08 | 2.3e-05 | - | 0.332 | -11.1% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | -5.0e-07 | 2.1e-05 | - | 0.398 | +6.5% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | 2.3e-07 | 2.2e-05 | - | 0.404 | +8.1% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | 8.2e-08 | 2.3e-05 | - | 0.365 | -2.2% | 1.3e-02 |
| probe | f64 | full | f64 | native |  |  | -5.2e-08 | 2.3e-05 | - | 0.341 | -8.7% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -5.6e-07 | 2.3e-05 | - | 0.417 | +11.6% | 1.8e-02 |
| probe | f64 | full | f64 | native |  |  | 3.1e-07 | 2.4e-05 | - | 0.409 | +9.4% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | 2.4e-07 | 2.4e-05 | - | 0.410 | +9.5% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | -5.8e-07 | 2.2e-05 | - | 0.373 | -0.3% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | -1.3e-07 | 2.2e-05 | - | 0.402 | +7.6% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | -5.4e-10 | 2.3e-05 | - | 0.397 | +6.3% | 2.0e-02 |
| probe | f64 | full | f64 | native |  |  | 1.2e-07 | 2.2e-05 | - | 0.462 | +23.5% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | -4.7e-07 | 2.4e-05 | - | 0.416 | +11.4% | 1.5e-02 |
| probe | f64 | full | f64 | native |  |  | 4.4e-09 | 2.3e-05 | - | 0.373 | -0.3% | 1.5e-02 |
| probe | f64 | full | f64 | native |  |  | 2.7e-07 | 2.3e-05 | - | 0.398 | +6.5% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | -1.9e-07 | 2.2e-05 | - | 0.424 | +13.5% | 2.1e-02 |
| probe | f64 | full | f64 | native |  |  | -1.5e-07 | 2.4e-05 | - | 0.367 | -1.9% | 1.4e-02 |
| probe | f64 | full | f64 | native |  |  | 1.7e-07 | 2.2e-05 | - | 0.419 | +12.1% | 1.6e-02 |
| probe | f64 | full | f64 | native |  |  | 1.9e-07 | 2.3e-05 | - | 0.441 | +18.1% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | 2.6e-09 | 2.2e-05 | - | 0.437 | +16.8% | 2.0e-02 |
| probe | f64 | full | f64 | native |  |  | -2.3e-07 | 2.4e-05 | - | 0.386 | +3.4% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | -4.1e-08 | 2.3e-05 | - | 0.421 | +12.5% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -2.0e-07 | 2.3e-05 | - | 0.349 | -6.5% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | -3.7e-07 | 2.2e-05 | - | 0.364 | -2.6% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | -2.1e-07 | 2.3e-05 | - | 0.474 | +26.7% | 1.8e-02 |
| probe | f64 | full | f64 | native |  |  | 2.5e-07 | 2.2e-05 | - | 0.412 | +10.1% | 1.8e-02 |
| probe | f64 | full | f64 | native |  |  | -1.9e-07 | 2.4e-05 | - | 0.367 | -1.9% | 1.5e-02 |
| probe | f64 | full | f64 | native |  |  | -7.8e-08 | 2.2e-05 | - | 0.382 | +2.1% | 1.3e-02 |
| probe | f64 | full | f64 | native |  |  | 7.6e-08 | 2.2e-05 | - | 0.332 | -11.2% | 2.1e-02 |
| probe | f64 | full | f64 | native |  |  | -2.9e-07 | 2.2e-05 | - | 0.404 | +8.0% | 1.9e-02 |
| probe | f64 | full | f64 | native |  |  | -1.4e-07 | 2.2e-05 | - | 0.390 | +4.4% | 1.7e-02 |
| probe | f64 | full | f64 | native |  |  | -8.3e-07 | 2.4e-05 | - | 0.360 | -3.6% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.8e-04 | 7.9e-04 | - | 0.414 | +10.7% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 5.8e-04 | 4.9e-04 | - | 0.416 | +11.3% | 2.0e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.8e-06 | 4.5e-04 | - | 0.460 | +23.0% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 5.1e-04 | 4.6e-04 | - | 0.450 | +20.4% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -6.7e-05 | 5.4e-04 | - | 0.416 | +11.3% | 1.8e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.6e-04 | 5.3e-04 | - | 0.408 | +9.1% | 1.8e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.1e-04 | 5.2e-04 | - | 0.436 | +16.7% | 1.6e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 7.6e-05 | 5.2e-04 | 4.62 | - | - | - |
| probe | f64 | quant | f32 | native | int8 | exact | 6.4e-05 | 8.2e-04 | - | 0.433 | +15.7% | 2.0e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 5.0e-04 | 5.4e-04 | - | 0.423 | +13.3% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 3.1e-04 | 4.5e-04 | - | 0.422 | +12.9% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -1.2e-04 | 8.8e-04 | - | 0.433 | +15.9% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -1.9e-05 | 7.7e-04 | 8.92 | - | - | - |
| probe | f64 | quant | f32 | native | int8 | exact | 2.0e-05 | 8.9e-04 | - | 0.416 | +11.3% | 1.4e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 6.2e-04 | 6.9e-04 | - | 0.405 | +8.4% | 2.0e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -2.8e-04 | 6.4e-04 | - | 0.432 | +15.5% | 1.6e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.8e-04 | 5.0e-04 | - | 0.451 | +20.5% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 8.8e-04 | 3.8e-04 | - | 0.364 | -2.6% | 1.6e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 3.3e-04 | 7.5e-04 | - | 0.394 | +5.3% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.7e-04 | 5.7e-04 | - | 0.368 | -1.5% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.8e-04 | 6.3e-04 | - | 0.402 | +7.5% | 1.8e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.9e-04 | 4.7e-04 | - | 0.372 | -0.4% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.7e-05 | 6.1e-04 | - | 0.381 | +1.9% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.5e-05 | 3.2e-04 | - | 0.414 | +10.8% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.1e-04 | 8.6e-04 | - | 0.365 | -2.4% | 1.8e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 5.3e-04 | 6.0e-04 | - | 0.381 | +1.9% | 2.0e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 3.9e-04 | 6.7e-04 | - | 0.344 | -7.9% | 2.4e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 4.5e-04 | 4.4e-04 | - | 0.426 | +14.0% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.8e-04 | 9.6e-04 | - | 0.387 | +3.4% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 9.6e-05 | 7.1e-04 | 8.50 | - | - | - |
| probe | f64 | quant | f32 | native | int8 | exact | 8.7e-05 | 6.2e-04 | - | 0.391 | +4.5% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -7.2e-05 | 6.8e-04 | - | 0.387 | +3.5% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.9e-04 | 5.7e-04 | - | 0.406 | +8.7% | 2.1e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -2.2e-04 | 5.7e-04 | - | 0.393 | +5.0% | 1.4e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 4.2e-04 | 4.4e-04 | - | 0.410 | +9.6% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 6.1e-05 | 6.1e-04 | - | 0.389 | +4.0% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -3.6e-04 | 7.5e-04 | - | 0.372 | -0.5% | 1.8e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.3e-04 | 7.1e-04 | - | 0.326 | -12.9% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -4.1e-06 | 5.0e-04 | - | 0.417 | +11.7% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -3.0e-04 | 7.7e-04 | - | 0.432 | +15.6% | 1.6e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 7.0e-05 | 6.6e-04 | - | 0.400 | +7.1% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.6e-04 | 4.6e-04 | - | 0.428 | +14.5% | 1.8e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 4.1e-04 | 1.2e-03 | - | 0.455 | +21.8% | 1.8e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.5e-04 | 7.8e-04 | - | 0.365 | -2.5% | 1.6e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.9e-04 | 4.2e-04 | - | 0.382 | +2.2% | 2.2e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 7.5e-05 | 5.3e-04 | - | 0.422 | +12.9% | 1.7e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -3.8e-05 | 1.1e-03 | - | 0.431 | +15.3% | 1.4e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 8.3e-04 | 4.5e-04 | 3.82 | - | - | - |
| probe | f64 | quant | f32 | native | int8 | exact | 3.5e-04 | 4.6e-04 | 7.84 | - | - | - |
| probe | f64 | quant | f32 | native | int8 | exact | -1.5e-04 | 8.2e-04 | - | 0.364 | -2.6% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 1.5e-04 | 3.9e-04 | - | 0.385 | +3.0% | 1.6e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 5.2e-05 | 5.3e-04 | - | 0.417 | +11.5% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 6.9e-05 | 5.2e-04 | - | 0.358 | -4.4% | 1.9e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 4.4e-04 | 6.1e-04 | - | 0.399 | +6.7% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.3e-04 | 4.2e-04 | - | 0.368 | -1.6% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.6e-04 | 7.2e-04 | - | 0.388 | +3.8% | 1.5e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 5.2e-04 | 4.2e-04 | - | 0.428 | +14.5% | 2.1e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | -1.9e-04 | 7.2e-04 | - | 0.425 | +13.8% | 2.0e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 2.7e-04 | 6.4e-04 | - | 0.408 | +9.2% | 1.8e-02 |
| probe | f64 | quant | f32 | native | int8 | exact | 8.2e-05 | 4.5e-04 | - | 0.392 | +4.8% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 3.3e-04 | 4.9e-04 | - | 0.373 | -0.4% | 2.1e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -4.6e-05 | 4.8e-04 | - | 0.378 | +1.1% | 1.9e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -9.6e-07 | 3.1e-04 | 4.12 | - | - | - |
| probe | f64 | quant | f32 | native | mxint8 | exact | -1.4e-04 | 3.6e-04 | - | 0.464 | +24.1% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 9.3e-05 | 3.6e-04 | - | 0.360 | -3.7% | 1.6e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.9e-04 | 3.2e-04 | - | 0.334 | -10.7% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 7.1e-06 | 4.0e-04 | - | 0.331 | -11.4% | 1.8e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 6.1e-05 | 5.3e-04 | - | 0.400 | +7.1% | 1.6e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.7e-05 | 5.1e-04 | - | 0.424 | +13.3% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -1.3e-04 | 4.7e-04 | - | 0.382 | +2.1% | 1.5e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.1e-05 | 3.2e-04 | - | 0.410 | +9.8% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 3.0e-04 | 3.8e-04 | - | 0.425 | +13.6% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -3.9e-06 | 3.6e-04 | - | 0.401 | +7.3% | 2.1e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 4.3e-05 | 3.0e-04 | - | 0.473 | +26.4% | 1.8e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -6.5e-06 | 3.6e-04 | - | 0.437 | +16.8% | 1.4e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.2e-04 | 5.0e-04 | - | 0.363 | -3.0% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.8e-04 | 5.1e-04 | - | 0.451 | +20.6% | 2.0e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.9e-05 | 4.9e-04 | - | 0.439 | +17.4% | 2.1e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -1.6e-04 | 5.9e-04 | - | 0.337 | -9.9% | 1.6e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -2.5e-04 | 4.9e-04 | - | 0.405 | +8.4% | 2.1e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -1.8e-04 | 3.9e-04 | - | 0.392 | +4.7% | 2.0e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.4e-04 | 3.8e-04 | - | 0.400 | +7.0% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -9.2e-05 | 4.4e-04 | 9.92 | - | - | - |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.3e-04 | 3.2e-04 | - | 0.367 | -1.8% | 1.4e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -5.4e-05 | 4.8e-04 | - | 0.346 | -7.3% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 3.1e-04 | 3.3e-04 | - | 0.355 | -4.9% | 1.6e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 9.0e-05 | 4.2e-04 | - | 0.385 | +3.1% | 1.5e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 3.3e-04 | 6.8e-04 | - | 0.408 | +9.1% | 1.6e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -1.4e-04 | 4.3e-04 | - | 0.349 | -6.5% | 1.9e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 9.5e-05 | 4.1e-04 | - | 0.349 | -6.7% | 1.6e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.6e-04 | 3.7e-04 | - | 0.380 | +1.6% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 4.0e-04 | 4.6e-04 | - | 0.433 | +15.9% | 1.5e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -8.4e-05 | 4.8e-04 | - | 0.459 | +22.8% | 2.0e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.6e-04 | 3.6e-04 | - | 0.460 | +23.0% | 1.5e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -4.7e-05 | 4.0e-04 | - | 0.392 | +5.0% | 1.5e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -4.0e-05 | 4.6e-04 | - | 0.405 | +8.3% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.6e-04 | 4.0e-04 | - | 0.445 | +19.1% | 1.9e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.1e-04 | 3.6e-04 | - | 0.326 | -12.9% | 1.6e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -8.7e-06 | 4.2e-04 | - | 0.399 | +6.7% | 1.4e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.2e-04 | 4.5e-04 | - | 0.386 | +3.3% | 1.8e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.9e-04 | 3.7e-04 | - | 0.432 | +15.6% | 1.9e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -7.9e-05 | 5.5e-04 | - | 0.349 | -6.5% | 1.5e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 5.6e-05 | 3.6e-04 | - | 0.346 | -7.4% | 1.9e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.4e-04 | 3.6e-04 | - | 0.376 | +0.7% | 2.0e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 7.6e-05 | 4.0e-04 | - | 0.419 | +12.0% | 1.8e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -3.4e-04 | 3.8e-04 | - | 0.350 | -6.5% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -3.8e-04 | 2.8e-04 | 2.64 | - | - | - |
| probe | f64 | quant | f32 | native | mxint8 | exact | -1.1e-04 | 3.0e-04 | - | 0.354 | -5.4% | 1.8e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -1.6e-04 | 3.9e-04 | 7.28 | - | - | - |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.4e-04 | 3.6e-04 | - | 0.370 | -1.1% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.6e-05 | 5.4e-04 | - | 0.356 | -4.8% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.8e-04 | 4.3e-04 | - | 0.395 | +5.7% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -3.7e-04 | 2.2e-04 | 1.86 | - | - | - |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.2e-04 | 5.5e-04 | - | 0.420 | +12.2% | 1.5e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 2.7e-04 | 3.7e-04 | - | 0.360 | -3.7% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.1e-04 | 4.0e-04 | - | 0.400 | +7.0% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 5.9e-05 | 4.1e-04 | - | 0.415 | +10.9% | 2.1e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 8.3e-05 | 4.1e-04 | - | 0.392 | +4.9% | 1.8e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | 1.7e-04 | 3.4e-04 | - | 0.312 | -16.6% | 1.7e-02 |
| probe | f64 | quant | f32 | native | mxint8 | exact | -3.1e-04 | 4.1e-04 | - | 0.369 | -1.3% | 1.6e-02 |
| repfull | f64 | full | fp16 | native |  |  | 2.2e-05 | 1.1e-04 | - | 0.444 | +18.7% | 2.6e-02 |
| repfull | f64 | full | fp16 | native |  |  | 1.7e-04 | 1.2e-04 | - | 0.410 | +9.6% | 2.5e-02 |
| repfull | f64 | full | fp16 | native |  |  | 9.6e-05 | 1.5e-04 | - | 0.432 | +15.6% | 2.2e-02 |
| repfull | f64 | full | fp16 | quire |  |  | 1.9e-04 | 8.6e-05 | - | 0.394 | +5.4% | 2.4e-02 |
| repfull | f64 | full | fp16 | quire |  |  | 5.1e-05 | 1.2e-04 | - | 0.396 | +5.9% | 2.4e-02 |
| repfull | f64 | full | fp16 | quire |  |  | 2.6e-04 | 8.9e-05 | - | 0.343 | -8.3% | 2.8e-02 |
| repfull | f64 | full | p16e1 | native |  |  | 6.0e-05 | 4.2e-05 | - | 0.344 | -8.0% | 2.2e-02 |
| repfull | f64 | full | p16e1 | native |  |  | 1.2e-05 | 4.6e-05 | - | 0.324 | -13.4% | 2.3e-02 |
| repfull | f64 | full | p16e1 | native |  |  | 1.0e-04 | 6.8e-05 | - | 0.373 | -0.2% | 2.3e-02 |
| repfull | f64 | full | p16e1 | quire |  |  | -5.3e-05 | 4.3e-05 | - | 0.434 | +16.2% | 2.5e-02 |
| repfull | f64 | full | p16e1 | quire |  |  | 2.2e-05 | 4.2e-05 | - | 0.523 | +39.8% | 2.8e-02 |
| repfull | f64 | full | p16e1 | quire |  |  | 2.6e-05 | 6.4e-05 | - | 0.398 | +6.4% | 2.1e-02 |
| repfull | f64 | full | p16e2 | native |  |  | -1.6e-05 | 6.1e-05 | - | 0.431 | +15.3% | 2.3e-02 |
| repfull | f64 | full | p16e2 | native |  |  | 4.9e-05 | 7.4e-05 | - | 0.335 | -10.5% | 2.3e-02 |
| repfull | f64 | full | p16e2 | native |  |  | -5.8e-05 | 7.1e-05 | - | 0.328 | -12.2% | 2.8e-02 |
| repfull | f64 | full | p16e2 | quire |  |  | 3.6e-05 | 7.6e-05 | - | 0.299 | -20.0% | 2.4e-02 |
| repfull | f64 | full | p16e2 | quire |  |  | 7.0e-05 | 5.8e-05 | - | 0.340 | -9.1% | 2.3e-02 |
| repfull | f64 | full | p16e2 | quire |  |  | 4.0e-05 | 5.0e-05 | - | 0.434 | +16.2% | 1.9e-02 |
