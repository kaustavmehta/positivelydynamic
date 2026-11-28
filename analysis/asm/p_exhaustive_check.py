"""Exhaustive check of every posit<16,2> and posit<8,2> bit pattern: the double value Universal
produces vs SoftPosit (posit_2 stores the X-bit pattern left-aligned in a 32-bit word)."""
import numpy as np, softposit as sp
tot = 0
for nb, fn in [(16, 'p16e2_all.f64'), (8, 'p8e2_all.f64')]:
    u = np.fromfile(fn); bad = 0
    for b in range(2 ** nb):
        p = sp.posit_2(0.0, nb); p.fromBits(b << (32 - nb)); ref = float(p)
        ok = (not np.isfinite(u[b])) if b == 2 ** (nb - 1) else (ref == u[b])
        bad += (not ok)
    print(f'posit<{nb},2>: all {2**nb} patterns, Universal vs SoftPosit value mismatches: {bad}'); tot += bad
raise SystemExit(1 if tot else 0)
