"""Check Universal-emulated arithmetic against independent references:
IEEE fp16 -> numpy float16, bfloat16 -> ml_dtypes, posits -> SoftPosit (posit8/16 and posit_2).
Run from the directory holding fmt_dump output. Prints mismatch counts; exit 1 on any mismatch."""
import sys, numpy as np, ml_dtypes, softposit as sp
from fractions import Fraction
N_CHECK = int(sys.argv[1]) if len(sys.argv) > 1 else 50000
LEN = 32

def same(a, b):
    return (a == b) | (np.isnan(a) & np.isnan(b))

def ieee_ref(dt, rows):
    a, b = rows[:, 0], rows[:, 1]
    with np.errstate(all='ignore'):
        exact = [a + b, a - b, a * b, a / b, np.sqrt(np.abs(a))]
    return np.stack([np.asarray(e, np.float64).astype(dt).astype(np.float64) for e in exact], 1)

def posit_ctor(tag):
    if tag == 'p8e0':  return lambda x: sp.posit8(x)
    if tag == 'p16e1': return lambda x: sp.posit16(x)
    nb = {'p8e2': 8, 'p16e2': 16, 'p32e2': 32}[tag]
    return lambda x: sp.posit_2(x, nb)

def quire_ctor(tag):
    if tag == 'p8e0':  return lambda: sp.quire8()
    if tag == 'p16e1': return lambda: sp.quire16()
    nb = {'p8e2': 8, 'p16e2': 16, 'p32e2': 32}[tag]
    return lambda: sp.quire_2(nb)

def posit_ref(tag, rows):
    P = posit_ctor(tag); out = np.empty((len(rows), 5))
    for k, (a, b) in enumerate(rows[:, :2]):
        pa, pb = P(float(a)), P(float(b))
        assert float(pa) == a and float(pb) == b, 'operand not exact'
        out[k] = [float(pa + pb), float(pa - pb), float(pa * pb), float(pa / pb), float(P(abs(float(a))).sqrt())]
    return out

def round_fraction(fr, dt):
    """Correctly round an exact rational to IEEE-like dtype dt (RNE)."""
    fi = ml_dtypes.finfo(dt) if dt is ml_dtypes.bfloat16 else np.finfo(dt)
    mx = Fraction(float(fi.max)); half_ulp = Fraction(float(fi.max)) * Fraction(1, 2 ** (fi.nmant + 2))
    if abs(fr) >= mx + half_ulp:            # IEEE overflow under round-to-nearest -> infinity
        return float('inf') if fr > 0 else float('-inf')
    with np.errstate(all='ignore'):
        c = np.array(float(fr)).astype(dt)
    best = None
    for cand in [c, np.nextafter(c, dt(np.inf)), np.nextafter(c, dt(-np.inf))]:
        if not np.isfinite(float(cand)): continue
        d = abs(Fraction(float(cand)) - fr)
        bits = np.array(cand).view(np.uint16 if np.dtype(dt).itemsize == 2 else np.uint8)
        key = (d, int(bits) & 1)
        if best is None or key < best[0]: best = (key, float(cand))
    return best[1]

bad_total = 0
for tag in ['fp16', 'bf16', 'p16e2', 'p16e1', 'p8e2', 'p8e0', 'p32e2']:
    rows = np.fromfile(f'{tag}.f64').reshape(-1, 7)[:N_CHECK]
    if tag == 'fp16': ref = ieee_ref(np.float16, rows)
    elif tag == 'bf16': ref = ieee_ref(ml_dtypes.bfloat16, rows)
    else: ref = posit_ref(tag, rows)
    mism = (~same(rows[:, 2:], ref)).sum(0)
    q = np.fromfile(f'{tag}_quire.f64').reshape(-1, 2 * LEN + 1)
    qbad = 0
    for row in q:
        x, y, r = row[:LEN], row[LEN:2 * LEN], row[-1]
        if tag in ('fp16', 'bf16'):
            exact = sum(Fraction(float(a)) * Fraction(float(b)) for a, b in zip(x, y))
            ref_q = round_fraction(exact, np.float16 if tag == 'fp16' else ml_dtypes.bfloat16)
        else:
            P = posit_ctor(tag); Q = quire_ctor(tag)(); Q.clr()
            for a, b in zip(x, y): Q.qma(P(float(a)), P(float(b)))
            ref_q = float(Q.toPosit())
        if not (ref_q == r or (np.isnan(ref_q) and np.isnan(r))): qbad += 1
    print(f'{tag:6s} scalar ops checked {len(rows):7d} x5  mismatches add/sub/mul/div/sqrt = {list(mism)}   quire dots {len(q)} mismatches {qbad}')
    bad_total += int(mism.sum()) + qbad
print('TOTAL MISMATCHES', bad_total)
sys.exit(1 if bad_total else 0)
