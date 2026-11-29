#!/usr/bin/env python3
"""Cross-check the exact reference models (gen/numref.py) against independent
implementations: Universal (posit decode, add, mul) and numpy / ml_dtypes
(float decode, add, mul).  Writes results/reference_selfcheck.txt."""
import os
import random
import subprocess
import sys
from fractions import Fraction

import ml_dtypes
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from numref import (posit_decode, posit_round, NAR, FP32, FP16, BF16, FP8E4M3,  # noqa: E402
                    FP8E4M3FN, f_decode, f_value, f_add, f_mul, f_is_nan, NAN, PINF, NINF)

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(HW, "build", "posit_ref")


def uni(n, es, op, rows):
    inp = "\n".join(" ".join("%x" % v for v in r) for r in rows) + "\n"
    return subprocess.run([EXE, str(n), str(es), op], input=inp, capture_output=True,
                          text=True, check=True).stdout.split()


def main():
    rng = random.Random(12345)
    out = ["reference self-check (numref vs Universal / numpy / ml_dtypes)"]
    for n, es in [(8, 0), (8, 2), (16, 1), (16, 2), (32, 2)]:
        xs = list(range(1 << n)) if n <= 16 else [rng.getrandbits(32) for _ in range(50000)]
        dec = uni(n, es, "decode", [(x,) for x in xs])
        bad = 0
        for x, o in zip(xs, dec):
            v = posit_decode(x, n, es)
            ok = (v is NAR) if o == "nar" else (v is not NAR and Fraction(float.fromhex(o)) == v)
            bad += not ok
        line = "posit<%d,%d> decode: %d values (%s), %d mismatches" % (
            n, es, len(xs), "exhaustive" if n <= 16 else "random", bad)
        pairs = [(rng.getrandbits(n), rng.getrandbits(n)) for _ in range(20000)]
        for op in ("add", "mul"):
            res = uni(n, es, op, pairs)
            b2 = 0
            for (a, b), o in zip(pairs, res):
                x, y = posit_decode(a, n, es), posit_decode(b, n, es)
                r = NAR if (x is NAR or y is NAR) else (x + y if op == "add" else x * y)
                b2 += posit_round(r, n, es) != int(o, 16)
            line += "; %s: 20000 random pairs, %d mismatches" % (op, b2)
        out.append(line)
    nrng = np.random.default_rng(1)
    for F, dt in [(FP16, np.float16), (BF16, ml_dtypes.bfloat16), (FP8E4M3, ml_dtypes.float8_e4m3),
                  (FP8E4M3FN, ml_dtypes.float8_e4m3fn), (FP32, np.float32)]:
        ut = {8: np.uint8, 16: np.uint16, 32: np.uint32}[F.nbits]
        cnt = 20000
        a = nrng.integers(0, 1 << F.nbits, cnt, dtype=np.uint64).astype(ut)
        b = nrng.integers(0, 1 << F.nbits, cnt, dtype=np.uint64).astype(ut)
        with np.errstate(all="ignore"):
            fa = a.view(dt).astype(np.float64)
            fb = b.view(dt).astype(np.float64)
            bad = {"decode": 0, "add": 0, "mul": 0}
            for i in range(cnt):
                d = f_decode(int(a[i]), F)
                if d == NAN:
                    ok = np.isnan(fa[i])
                elif d in (PINF, NINF):
                    ok = fa[i] == (np.inf if d == PINF else -np.inf)
                else:
                    ok = Fraction(float(fa[i])) == f_value(d)
                bad["decode"] += not ok
                for op in ("add", "mul"):
                    ref = fa[i] + fb[i] if op == "add" else fa[i] * fb[i]
                    r = int(np.array([ref]).astype(dt).view(ut)[0])
                    mine = f_add(int(a[i]), int(b[i]), F) if op == "add" else f_mul(int(a[i]), int(b[i]), F)
                    ok = f_is_nan(mine, F) if np.isnan(ref) else mine == r
                    bad[op] += not ok
        out.append("%s vs %s: %d random pairs, mismatches decode=%d add=%d mul=%d (numpy: float64 op then cast)"
                   % (F.name, np.dtype(dt).name, cnt, bad["decode"], bad["add"], bad["mul"]))
    os.makedirs(os.path.join(HW, "results"), exist_ok=True)
    open(os.path.join(HW, "results", "reference_selfcheck.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
