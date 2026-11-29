"""Registry of every hardware unit: wrapper Verilog, input packing, test
vector generation and exact reference results."""
import os
import random
import subprocess
import zlib
from fractions import Fraction

from numref import (posit_decode, posit_round, NAR, FFmt, FP32, FP16, BF16,
                    FP8E4M3, FP8E4M3FN, f_decode, f_value, f_round, f_add,
                    f_mul, f_fma, f_is_nan, NAN, PINF, NINF)

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(HW, "build")
HF_VENDOR = os.path.join(HW, "vendor", "HardFloat-1", "source")
HF = os.path.join(BUILD, "hardfloat", "source")   # patched copy made by flow.py prep
PACO_SRC = os.path.join(os.path.dirname(HW), "third_party", "PACoGen")

HF_FILES = [os.path.join(HF, f) for f in [
    "HardFloat_primitives.v", "HardFloat_rawFN.v", "RISCV/HardFloat_specialize.v",
    "isSigNaNRecFN.v", "fNToRecFN.v", "recFNToFN.v", "addRecFN.v", "mulRecFN.v",
    "mulAddRecFN.v"]]
HF_INC = [HF, os.path.join(HF, "RISCV")]
PA_FILE = os.path.join(BUILD, "pacogen", "pa_posit_add.v")
PM_FILE = os.path.join(BUILD, "pacogen", "pm_posit_mult.v")
RTL = os.path.join(HW, "rtl")
OWN_FILES = [os.path.join(RTL, f) for f in ["common.v", "quire.v", "mx_int.v", "posit_core.v"]]

SRC_HF = "Berkeley HardFloat Release 1 (Verilog; HardFloat-1.zip)"
SRC_PACO = "PACoGen @5f6572c (renamed copy)"
SRC_OWN = "this work (hw/rtl)"
SRC_OWN_PACODEC = "this work + PACoGen decoder"

N_RAND = int(os.environ.get("HW_NRAND", "100000"))


def seed_for(name):
    return 20241128 + zlib.crc32(name.encode())


def mask(n):
    return (1 << n) - 1


def pack(fields):
    """fields: list of (value, width), first is most significant"""
    v = 0
    for val, w in fields:
        v = (v << w) | (val & mask(w))
    return v


# ---------------------------------------------------------------------------
# Unit description
# ---------------------------------------------------------------------------
class Unit:
    def __init__(self, name, fmt, unit, bits, source, top, iw, ow, files,
                 incs, wrapper, gen, notes="", compare=None, classify=None):
        self.name, self.fmt, self.unit, self.bits = name, fmt, unit, bits
        self.source, self.top, self.iw, self.ow = source, top, iw, ow
        self.files, self.incs, self.wrapper = files, incs, wrapper
        self.gen = gen           # gen(rng) -> (inputs list[int], expected list[int], info dict)
        self.notes = notes
        self.compare = compare or (lambda got, exp, inp: got == exp)
        self.classify = classify  # classify(got, exp, inp) -> str (for mismatches)

    def wrapper_path(self):
        return os.path.join(BUILD, "wrap", self.name + ".v")

    def all_files(self):
        return list(self.files) + [self.wrapper_path()]


UNITS = []


def add_unit(u):
    UNITS.append(u)
    return u


# ---------------------------------------------------------------------------
# Universal-library reference (posits)
# ---------------------------------------------------------------------------
def universal(n, es, op, rows):
    exe = os.path.join(BUILD, "posit_ref")
    inp = "\n".join(" ".join("%x" % v for v in r) for r in rows) + "\n"
    out = subprocess.run([exe, str(n), str(es), op], input=inp,
                         capture_output=True, text=True, check=True).stdout.split()
    assert len(out) == len(rows)
    return [int(o, 16) for o in out]


# ---------------------------------------------------------------------------
# Posit vector generators
# ---------------------------------------------------------------------------
def posit_specials(n, es):
    m = mask(n)
    vals = {0, 1 << (n - 1), 1, m, (1 << (n - 1)) - 1, (1 << (n - 1)) + 1,
            1 << (n - 2), (-(1 << (n - 2))) & m, 2, (-2) & m,
            (1 << (n - 1)) - 2, (1 << (n - 1)) + 2, (1 << (n - 2)) + 1, (1 << (n - 2)) - 1}
    return sorted(vals)


def posit_pairs(rng, n, es, count):
    m = mask(n)
    sp = posit_specials(n, es)
    pairs = [(a, b) for a in sp for b in sp]
    for i in range(count):
        t = rng.random()
        a = rng.getrandbits(n)
        if t < 0.5:
            b = rng.getrandbits(n)
        elif t < 0.8:
            # near-cancellation: b ~ -a
            b = (-a + rng.randint(-8, 8)) & m
        else:
            # similar magnitude, either sign
            b = (a + rng.randint(-(1 << (n // 2)), 1 << (n // 2))) & m
            if rng.random() < 0.5:
                b = (-b) & m
        pairs.append((a, b))
    return pairs


def classify_posit(n, es_):
    m = mask(n)

    def f(got, exp, inp):
        return g(got, exp, inp) + ("@central" if region(exp) else "@tails")

    def region(e):
        v = posit_decode(e, n, es_)
        return v is not NAR and v != 0 and Fraction(1, 16) <= abs(v) <= 16

    def g(got, exp, inp):
        if exp == 1 << (n - 1) or got == 1 << (n - 1):
            return "NaR_handling"
        if got == 0 and exp in (1, m):
            return "rounds_to_zero_instead_of_minpos"
        if exp == 0:
            return "nonzero_for_exact_zero"
        d = (got - exp) & m
        if d in (1, m):
            # one encoding step away
            return "off_by_one_ulp"
        return "other"
    return f


def make_paco(n, es, op):
    name = "posit%d_%d_%s" % (n, es, op)
    fmt = "posit%d_%d" % (n, es)
    if op == "add":
        body = ("    pa_posit_add #(.N(%d), .es(%d)) u (.in1(x[%d:%d]), .in2(x[%d:0]), .start(1'b1),"
                " .out(y), .inf(), .zero(), .done());\n" % (n, es, 2 * n - 1, n, n - 1))
        iw = 2 * n
        files = [PA_FILE]
    elif op == "mul":
        body = ("    pm_posit_mult #(.N(%d), .es(%d)) u (.in1(x[%d:%d]), .in2(x[%d:0]), .start(1'b1),"
                " .out(y), .inf(), .zero(), .done());\n" % (n, es, 2 * n - 1, n, n - 1))
        iw = 2 * n
        files = [PM_FILE]
    else:  # mac = round(round(a*b) + c)
        body = ("    wire [%d:0] p;\n" % (n - 1) +
                "    pm_posit_mult #(.N(%d), .es(%d)) um (.in1(x[%d:%d]), .in2(x[%d:%d]), .start(1'b1),"
                " .out(p), .inf(), .zero(), .done());\n" % (n, es, 3 * n - 1, 2 * n, 2 * n - 1, n) +
                "    pa_posit_add #(.N(%d), .es(%d)) ua (.in1(p), .in2(x[%d:0]), .start(1'b1),"
                " .out(y), .inf(), .zero(), .done());\n" % (n, es, n - 1))
        iw = 3 * n
        files = [PM_FILE, PA_FILE]
    wrapper = "module %s (input [%d:0] x, output [%d:0] y);\n%sendmodule\n" % (name, iw - 1, n - 1, body)

    def gen(rng):
        if op in ("add", "mul"):
            if n == 8:
                rows = [(a, b) for a in range(256) for b in range(256)]
            else:
                rows = posit_pairs(rng, n, es, N_RAND)
            exp = universal(n, es, op, rows)
            # independent cross-check of the Universal result with exact rationals
            agree = 0
            for (a, b), e in zip(rows, exp):
                x, y = posit_decode(a, n, es), posit_decode(b, n, es)
                r = NAR if (x is NAR or y is NAR) else (x + y if op == "add" else x * y)
                agree += posit_round(r, n, es) == e
            info = {"ref": "Universal posit<%d,%d>; exact-rational cross-check agrees on %d/%d"
                    % (n, es, agree, len(rows))}
            inputs = [pack([(a, n), (b, n)]) for a, b in rows]
        else:
            pairs = posit_pairs(rng, n, es, N_RAND)
            rows = [(a, b, rng.getrandbits(n) if rng.random() < 0.5 else
                     posit_round(Fraction(-1) * (posit_decode(a, n, es) if posit_decode(a, n, es) is not NAR else 0)
                                 * (posit_decode(b, n, es) if posit_decode(b, n, es) is not NAR else 0)
                                 * Fraction(rng.randint(90, 110), 100), n, es))
                    for a, b in pairs]
            exp = universal(n, es, "mac", rows)
            info = {"ref": "Universal posit<%d,%d>: round(round(a*b)+c)" % (n, es)}
            inputs = [pack([(a, n), (b, n), (c, n)]) for a, b, c in rows]
        return inputs, exp, info

    return Unit(name, fmt, op, n, SRC_PACO, name, iw, n, files, [], wrapper, gen,
                notes="PACoGen es=%d; MAC = mult then add (two roundings)" % es if op == "mac"
                else "PACoGen es=%d" % es, classify=classify_posit(n, es))


# ---------------------------------------------------------------------------
# In-house posit add/mul (rtl/posit_core.v) -- supports es = 0
# ---------------------------------------------------------------------------
def make_own_posit(n, es, op):
    name = "own_posit%d_%d_%s" % (n, es, op)
    fmt = "posit%d_%d" % (n, es)
    mod = "posit_add_own" if op == "add" else "posit_mul_own"
    iw = 2 * n
    if op == "mac":
        iw = 3 * n
        wrapper = ("module %s (input [%d:0] x, output [%d:0] y);\n"
                   "    wire [%d:0] p;\n"
                   "    posit_mul_own #(.N(%d), .ES(%d)) um (.a(x[%d:%d]), .b(x[%d:%d]), .p(p));\n"
                   "    posit_add_own #(.N(%d), .ES(%d)) ua (.a(p), .b(x[%d:0]), .p(y));\nendmodule\n"
                   % (name, iw - 1, n - 1, n - 1, n, es, 3 * n - 1, 2 * n, 2 * n - 1, n, n, es, n - 1))
    else:
        wrapper = ("module %s (input [%d:0] x, output [%d:0] y);\n"
                   "    %s #(.N(%d), .ES(%d)) u (.a(x[%d:%d]), .b(x[%d:0]), .p(y));\nendmodule\n"
                   % (name, 2 * n - 1, n - 1, mod, n, es, 2 * n - 1, n, n - 1))

    def gen(rng):
        if op == "mac":
            pairs = posit_pairs(rng, n, es, N_RAND)
            rows = []
            for a, b in pairs:
                va, vb = posit_decode(a, n, es), posit_decode(b, n, es)
                if rng.random() < 0.5 or va is NAR or vb is NAR:
                    c = rng.getrandbits(n)
                else:
                    c = posit_round(-va * vb * Fraction(rng.randint(90, 110), 100), n, es)
                rows.append((a, b, c))
            exp = universal(n, es, "mac", rows)
            return ([pack([(a, n), (b, n), (c, n)]) for a, b, c in rows], exp,
                    {"ref": "Universal posit<%d,%d>: round(round(a*b)+c)" % (n, es)})
        if n == 8:
            rows = [(a, b) for a in range(256) for b in range(256)]
        else:
            rows = posit_pairs(rng, n, es, N_RAND)
        exp = universal(n, es, op, rows)
        return [pack([(a, n), (b, n)]) for a, b in rows], exp, {"ref": "Universal posit<%d,%d>" % (n, es)}

    return Unit(name, fmt, op, n, SRC_OWN, name, iw, n, OWN_FILES + [PA_FILE], [], wrapper, gen,
                notes="in-house posit core (Standard-2022 rounding)" +
                ("; MAC = mult then add (two roundings)" if op == "mac" else ""),
                classify=classify_posit(n, es))


# ---------------------------------------------------------------------------
# HardFloat IEEE units
# ---------------------------------------------------------------------------
def float_specials(F):
    t, w = F.t, F.w
    s = []
    for sign in (0, 1):
        sb = sign << (F.nbits - 1)
        for ef, m in [(0, 0), (0, 1), (0, mask(t)), (1, 0), (F.bias, 0), (F.bias, mask(t)),
                      (mask(w) - 1, mask(t)), (mask(w), 0), (mask(w), 1 << (t - 1)), (mask(w), 1)]:
            s.append(sb | (ef << t) | m)
    return s


def rand_float(rng, F, near_exp=None):
    t, w = F.t, F.w
    r = rng.random()
    if near_exp is not None:
        ef = min(max(near_exp + rng.randint(-3, 3), 0), mask(w) - 1)
    elif r < 0.6:
        return rng.getrandbits(F.nbits)
    elif r < 0.8:
        ef = rng.randint(0, 3)  # subnormal / tiny
    else:
        ef = rng.randint(max(F.bias - 6, 0), min(F.bias + 6, mask(w) - 1))
    return (rng.getrandbits(1) << (F.nbits - 1)) | (ef << t) | rng.getrandbits(t)


def exp_field(v, F):
    return (v >> F.t) & mask(F.w)


def float_pairs(rng, F, count):
    sp = float_specials(F)
    rows = [(a, b) for a in sp for b in sp]
    for _ in range(count):
        a = rand_float(rng, F)
        if rng.random() < 0.5:
            b = rand_float(rng, F, near_exp=exp_field(a, F))
        else:
            b = rand_float(rng, F)
        rows.append((a, b))
    return rows


def float_triples(rng, F, count):
    sp = float_specials(F)
    rows = [(a, b, c) for a in sp[::2] for b in sp[::3] for c in sp]
    for _ in range(count):
        a = rand_float(rng, F)
        b = rand_float(rng, F)
        if rng.random() < 0.6:
            pe = exp_field(a, F) + exp_field(b, F) - F.bias
            c = rand_float(rng, F, near_exp=min(max(pe, 0), mask(F.w) - 1))
        else:
            c = rand_float(rng, F)
        rows.append((a, b, c))
    return rows


def nan_aware(F):
    def cmp(got, exp, inp):
        if f_is_nan(exp, F):
            return f_is_nan(got, F)
        return got == exp
    return cmp


def make_hf(F, label, op):
    name = "%s_%s" % (label, op)
    we, sw = F.w, F.t + 1
    n = F.nbits
    rw = we + sw + 1
    ctl = "`flControl_tininessAfterRounding"
    rm = "`round_near_even"
    head = '`include "HardFloat_consts.vi"\n'
    nin = 3 if op in ("mac", "fma") else 2
    iw = nin * n
    lines = ["module %s (input [%d:0] x, output [%d:0] y);" % (name, iw - 1, n - 1)]
    names = "abc"[:nin]
    for i, nm in enumerate(names):
        hi = iw - 1 - i * n
        lines.append("    wire [%d:0] r%s; fNToRecFN#(%d,%d) c%s (x[%d:%d], r%s);" % (rw - 1, nm, we, sw, nm, hi, hi - n + 1, nm))
    lines.append("    wire [%d:0] ro; wire [4:0] fl;" % (rw - 1))
    if op == "add":
        lines.append("    addRecFN#(%d,%d) u (%s, 1'b0, ra, rb, %s, ro, fl);" % (we, sw, ctl, rm))
    elif op == "mul":
        lines.append("    mulRecFN#(%d,%d) u (%s, ra, rb, %s, ro, fl);" % (we, sw, ctl, rm))
    elif op == "mac":
        lines.append("    wire [%d:0] rp; wire [4:0] fl1;" % (rw - 1))
        lines.append("    mulRecFN#(%d,%d) um (%s, ra, rb, %s, rp, fl1);" % (we, sw, ctl, rm))
        lines.append("    addRecFN#(%d,%d) ua (%s, 1'b0, rp, rc, %s, ro, fl);" % (we, sw, ctl, rm))
    else:
        lines.append("    mulAddRecFN#(%d,%d) u (%s, 2'b00, ra, rb, rc, %s, ro, fl);" % (we, sw, ctl, rm))
    lines.append("    recFNToFN#(%d,%d) co (ro, y);" % (we, sw))
    lines.append("endmodule")
    wrapper = head + "\n".join(lines) + "\n"

    def gen(rng):
        if op in ("add", "mul"):
            rows = [(a, b) for a in range(256) for b in range(256)] if n == 8 else float_pairs(rng, F, N_RAND)
            fn = f_add if op == "add" else f_mul
            exp = [fn(a, b, F) for a, b in rows]
            inputs = [pack([(a, n), (b, n)]) for a, b in rows]
        else:
            rows = float_triples(rng, F, N_RAND)
            if op == "fma":
                exp = [f_fma(a, b, c, F) for a, b, c in rows]
            else:
                exp = [f_add(f_mul(a, b, F), c, F) for a, b, c in rows]
            inputs = [pack([(a, n), (b, n), (c, n)]) for a, b, c in rows]
        return inputs, exp, {"ref": "exact rational + RNE rounding (numref), NaN payload ignored"}

    notes = {"add": "IEEE RNE, subnormals", "mul": "IEEE RNE, subnormals",
             "mac": "mul then add, two roundings, IEEE RNE, subnormals",
             "fma": "fused a*b+c, single rounding, IEEE RNE, subnormals"}[op]
    if F is FP8E4M3:
        notes += "; IEEE-style E4M3 (has Inf, max 240), not OCP E4M3FN"
    return Unit(name, label, op, n, SRC_HF, name, iw, n, HF_FILES, HF_INC, wrapper, gen,
                notes=notes + "; IEEE in/out incl. recoding", compare=nan_aware(F))


# ---------------------------------------------------------------------------
# Quire / Kulisch units
# ---------------------------------------------------------------------------
def posit_rand_md(rng, n, es):
    """posit drawn from a 'physics-like' range (|x| in ~[2^-10, 2^10])"""
    s = rng.uniform(-10, 10)
    x = Fraction(2 ** s).limit_denominator(1 << 40) * (1 if rng.random() < 0.5 else -1)
    return posit_round(x, n, es)


def quire_chains(rng, n, es, qw, lsb, count, mac_step):
    """Generate (q, a, b) states along exact accumulation chains."""
    rows = []
    m = mask(n)
    nar = 1 << (n - 1)
    while len(rows) < count:
        q = 0
        L = rng.randint(1, 64)
        kind = rng.random()
        for _ in range(L):
            if kind < 0.4:
                a, b = rng.getrandbits(n), rng.getrandbits(n)
                if a == nar and rng.random() < 0.9:
                    a = 0
                if b == nar and rng.random() < 0.9:
                    b = 1
            elif kind < 0.8:
                a, b = posit_rand_md(rng, n, es), posit_rand_md(rng, n, es)
            else:
                a = rng.choice([1, m, (1 << (n - 1)) - 1, (1 << (n - 1)) + 1, rng.getrandbits(n)])
                b = rng.choice([1, m, (1 << (n - 1)) - 1, (1 << (n - 1)) + 1, rng.getrandbits(n)])
            rows.append((q, a, b))
            q = mac_step(q, a, b)
    # random full-width quire states (two's complement wrap-around) and NaR quire
    for _ in range(count // 10):
        rows.append((rng.getrandbits(qw), rng.getrandbits(n), rng.getrandbits(n)))
    rows.append((1 << (qw - 1), 0x1, 0x1))
    return rows


def make_quire_posit(n, es):
    qw = 16 * n
    maxsc = (n - 2) << es
    lsb = Fraction(1, 1 << (2 * maxsc))
    nar = 1 << (n - 1)
    qnar = 1 << (qw - 1)
    bs = (n - 1).bit_length()
    scw = bs + es + 2
    shw = (4 * maxsc).bit_length()

    def step(q, a, b):
        if a == nar or b == nar or q == qnar:
            return qnar
        p = posit_decode(a, n, es) * posit_decode(b, n, es) / lsb
        assert p.denominator == 1
        return (q + int(p)) & mask(qw)

    name = "posit%d_%d_quire_mac" % (n, es)
    wrapper = ("module %s (input [%d:0] x, output [%d:0] y);\n"
               "    quire_mac_posit #(.N(%d), .ES(%d), .BS(%d), .SCW(%d), .SHW(%d)) u (.q(x[%d:%d]), .a(x[%d:%d]), .b(x[%d:0]), .qo(y));\n"
               "endmodule\n" % (name, qw + 2 * n - 1, qw - 1, n, es, bs, scw, shw,
                                qw + 2 * n - 1, 2 * n, 2 * n - 1, n, n - 1))

    def gen(rng):
        rows = quire_chains(rng, n, es, qw, lsb, N_RAND, step)
        exp = [step(q, a, b) for q, a, b in rows]
        return ([pack([(q, qw), (a, n), (b, n)]) for q, a, b in rows], exp,
                {"ref": "exact rational product (numref) added to quire integer, mod 2^%d" % qw})

    u1 = Unit(name, "posit%d_%d" % (n, es), "quire_mac", n, SRC_OWN_PACODEC, name, qw + 2 * n, qw,
              OWN_FILES + [PA_FILE], [], wrapper, gen,
              notes="exact a*b accumulated into %d-bit quire (lsb 2^-%d); NaR sticky" % (qw, 2 * maxsc))

    name2 = "posit%d_%d_quire_to_posit" % (n, es)
    lzw = (qw - 1).bit_length()
    wrapper2 = ("module %s (input [%d:0] x, output [%d:0] y);\n"
                "    quire_to_posit #(.N(%d), .ES(%d), .LZW(%d), .SCW(%d)) u (.q(x), .p(y));\nendmodule\n"
                % (name2, qw - 1, n - 1, n, es, lzw, lzw + 2))

    def gen2(rng):
        ch = quire_chains(rng, n, es, qw, lsb, N_RAND // 2, step)
        qs = [step(q, a, b) for q, a, b in ch]
        qs += [0, qnar, 1, mask(qw), (1 << (qw - 2)), mask(qw - 1)]
        for _ in range(N_RAND // 4):  # random magnitudes over the whole range
            k = rng.randint(0, qw - 2)
            v = rng.getrandbits(k + 1)
            qs.append(v if rng.random() < 0.5 else (-v) & mask(qw))
        for _ in range(N_RAND // 8):  # exact posit values and midpoints (tie cases)
            a = rng.getrandbits(n)
            b = (a + 1) & mask(n)
            va, vb = posit_decode(a, n, es), posit_decode(b, n, es)
            if va is NAR or vb is NAR:
                continue
            for v in (va, (va + vb) / 2):
                iv = v / lsb
                if iv.denominator == 1:
                    qs.append(int(iv) & mask(qw))
        exp = []
        for q in qs:
            if q == qnar:
                exp.append(nar)
            else:
                sv = q - (1 << qw) if q >> (qw - 1) else q
                exp.append(posit_round(Fraction(sv) * lsb, n, es))
        return qs, exp, {"ref": "exact quire value (Fraction) -> Standard-2022 posit rounding (numref)"}

    u2 = Unit(name2, "posit%d_%d" % (n, es), "quire_to_posit", n, SRC_OWN, name2, qw, n,
              OWN_FILES + [PA_FILE], [], wrapper2, gen2,
              notes="%d-bit quire -> posit, RNE + saturation; LZC is PACoGen LOD" % qw,
              classify=classify_posit(n, es))
    return [u1, u2]


def make_kulisch_fp(F, label):
    we, t = F.w, F.t
    magbits = 2 * t + (1 << (we + 1)) - 4
    accw = magbits + 32
    lsb_exp = 2 * (F.emin - t)
    lsb = Fraction(2) ** lsb_exp
    n = F.nbits

    def special(v):
        return exp_field(v, F) == mask(we)

    def step(qf, a, b):
        flag, acc = qf >> accw, qf & mask(accw)
        if special(a) or special(b) or flag:
            # accumulator contents are don't-care once the flag is set; model hardware exactly
            ma = ((1 if exp_field(a, F) else 0) << t) | (a & mask(t))
            mb = ((1 if exp_field(b, F) else 0) << t) | (b & mask(t))
            ea, eb = max(exp_field(a, F), 1), max(exp_field(b, F), 1)
            p = (ma * mb) << (ea + eb - 2)
            if (a ^ b) >> (n - 1):
                p = -p
            return (1 << accw) | ((acc + p) & mask(accw))
        p = f_value(f_decode(a, F)) * f_value(f_decode(b, F)) / lsb
        assert p.denominator == 1
        return (acc + int(p)) & mask(accw)

    name = "%s_kulisch_mac" % label
    wrapper = ("module %s (input [%d:0] x, output [%d:0] y);\n"
               "    kulisch_mac_fp #(.WE(%d), .T(%d), .ACCW(%d)) u (.q(x[%d:%d]), .a(x[%d:%d]), .b(x[%d:0]), .qo(y));\n"
               "endmodule\n" % (name, accw + 1 + 2 * n - 1, accw, we, t, accw,
                                accw + 2 * n, 2 * n, 2 * n - 1, n, n - 1))

    def gen(rng):
        rows = []
        while len(rows) < N_RAND:
            q = 0
            for _ in range(rng.randint(1, 64)):
                if rng.random() < 0.5:
                    a, b = rand_float(rng, F), rand_float(rng, F)
                else:
                    a = rand_float(rng, F, near_exp=F.bias + rng.randint(-8, 8))
                    b = rand_float(rng, F, near_exp=F.bias + rng.randint(-8, 8))
                if rng.random() < 0.95:  # keep most chains finite
                    if special(a):
                        a &= ~(1 << (t + we - 1))
                    if special(b):
                        b &= ~(1 << (t + we - 1))
                rows.append((q, a, b))
                q = step(q, a, b)
        for _ in range(N_RAND // 10):
            rows.append((rng.getrandbits(accw + 1), rng.getrandbits(n), rng.getrandbits(n)))
        exp = [step(q, a, b) for q, a, b in rows]
        return ([pack([(q, accw + 1), (a, n), (b, n)]) for q, a, b in rows], exp,
                {"ref": "exact rational product (numref) added to accumulator integer"})

    def cmp(got, exp, inp):
        if exp >> accw:
            return (got >> accw) == 1   # flag set: accumulator is don't-care
        return got == exp

    return Unit(name, label, "kulisch_mac", n, SRC_OWN, name, accw + 1 + 2 * n, accw + 1,
                OWN_FILES + [PA_FILE], [], wrapper, gen, compare=cmp,
                notes="exact a*b into %d-bit fixed-point acc (lsb 2^%d) + sticky Inf/NaN flag" % (accw, lsb_exp))


# ---------------------------------------------------------------------------
# MX block dot products
# ---------------------------------------------------------------------------
def s8(v):
    return v - 256 if v & 0x80 else v


def make_mx(kind):
    if kind == "int8":
        name, ow, fmt = "mxint8_dot32", 31, "mxint8"
    else:
        name, ow, fmt = "mxfp8_e4m3_dot32", 52, "mxfp8_e4m3"
    top = "mxint8_dot32" if kind == "int8" else "mxfp8_dot32"
    wrapper = ("module %s_w (input [527:0] x, output [%d:0] y);\n    %s u (.x(x), .y(y));\nendmodule\n"
               % (name, ow - 1, top))

    def ref(sa, sb, A, B):
        esum = sa + sb
        if kind == "int8":
            s = sum(s8(a) * s8(b) for a, b in zip(A, B))
            nan = int(sa == 255 or sb == 255)
            return (nan << 30) | (esum << 21) | (s & mask(21))
        nan = int(sa == 255 or sb == 255 or any((a & 0x7f) == 0x7f or (b & 0x7f) == 0x7f for a, b in zip(A, B)))
        if nan:
            return 1 << 51
        s = sum(f_value(f_decode(a, FP8E4M3FN)) * f_value(f_decode(b, FP8E4M3FN)) for a, b in zip(A, B))
        si = s * (1 << 18)
        assert si.denominator == 1
        return (esum << 42) | (int(si) & mask(42))

    def gen(rng):
        rows = []
        nblk = max(N_RAND // 5, 1000)
        for i in range(nblk):
            r = rng.random()
            sa = 255 if rng.random() < 0.01 else rng.randint(0, 254)
            sb = 255 if rng.random() < 0.01 else rng.randint(0, 254)
            if r < 0.7:
                A = [rng.getrandbits(8) for _ in range(32)]
                B = [rng.getrandbits(8) for _ in range(32)]
                if kind == "fp8" and rng.random() < 0.9:  # mostly NaN-free blocks
                    A = [a if (a & 0x7f) != 0x7f else a ^ 1 for a in A]
                    B = [b if (b & 0x7f) != 0x7f else b ^ 1 for b in B]
            elif r < 0.85:  # extreme magnitudes, same sign -> max carry growth
                big = 0x80 if kind == "int8" else 0x7e
                sg = rng.choice([0, 0x80])
                A = [big | (sg if kind == "fp8" else 0) for _ in range(32)]
                B = [big for _ in range(32)]
            else:  # cancellation
                A = [rng.getrandbits(8) for _ in range(16)]
                B = [rng.getrandbits(8) for _ in range(16)]
                if kind == "fp8":
                    A = [a if (a & 0x7f) != 0x7f else 0 for a in A]
                    B = [b if (b & 0x7f) != 0x7f else 0 for b in B]
                A = A + A
                B = B + [(b ^ 0x80) if kind == "fp8" else ((-s8(b)) & 0xff) for b in B]
            rows.append((sa, sb, A, B))
        inputs, exp = [], []
        for sa, sb, A, B in rows:
            v = (sa << 520) | (sb << 512)
            for i in range(32):
                v |= A[i] << (256 + 8 * i)
                v |= B[i] << (8 * i)
            inputs.append(v)
            exp.append(ref(sa, sb, A, B))
        return inputs, exp, {"ref": "exact integer / rational block sum (Python)"}

    if kind == "int8":
        cmp = None
        notes = "32 int8 products + exact adder tree (21b) + E8M0 scale add; no final FP32 conversion"
    else:
        def cmp(got, exp, inp):
            if exp >> 51:
                return (got >> 51) == 1
            return got == exp
        notes = "32 E4M3 products aligned to 36b fixed point + exact adder tree (42b) + scale add; no final FP32 conversion"
    return Unit(name, fmt, "block_dot32", 8, SRC_OWN, name + "_w", 528, ow, OWN_FILES + [PA_FILE], [],
                wrapper, gen, compare=cmp, notes=notes)


# ---------------------------------------------------------------------------
# integer / fixed point
# ---------------------------------------------------------------------------
def make_int(name, fmt, unit, bits, top, iw, ow, gen, notes):
    wrapper = "module %s (input [%d:0] x, output [%d:0] y);\n    %s u (.x(x), .y(y));\nendmodule\n" % (name, iw - 1, ow - 1, top)
    return Unit(name, fmt, unit, bits, SRC_OWN, name, iw, ow, OWN_FILES + [PA_FILE], [], wrapper, gen, notes=notes)


def int_units():
    def g_mul8(rng):
        rows = [(a, b) for a in range(256) for b in range(256)]
        return [pack([(a, 8), (b, 8)]) for a, b in rows], [(s8(a) * s8(b)) & 0xffff for a, b in rows], {"ref": "exhaustive, Python int"}

    def g_mac8(rng):
        rows = [(rng.getrandbits(8), rng.getrandbits(8), rng.getrandbits(32)) for _ in range(N_RAND)]
        rows += [(0x80, 0x80, 0x7fffffff), (0x80, 0x7f, 0x80000000), (0xff, 0xff, 0xffffffff)]
        return ([pack([(a, 8), (b, 8), (c, 32)]) for a, b, c in rows],
                [(c + s8(a) * s8(b)) & mask(32) for a, b, c in rows], {"ref": "Python int, mod 2^32"})

    def g_add(w):
        def g(rng):
            rows = [(rng.getrandbits(w), rng.getrandbits(w)) for _ in range(N_RAND)]
            rows += [(mask(w), 1), (1 << (w - 1), 1 << (w - 1)), (mask(w - 1), 1)]
            return [pack([(a, w), (b, w)]) for a, b in rows], [(a + b) & mask(w) for a, b in rows], {"ref": "Python int, mod 2^%d" % w}
        return g

    def g_mul32(rng):
        def sx(v):
            return v - (1 << 32) if v >> 31 else v
        rows = [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(N_RAND)]
        rows += [(1 << 31, 1 << 31), (mask(32), mask(32)), (1 << 31, mask(31))]
        return [pack([(a, 32), (b, 32)]) for a, b in rows], [(sx(a) * sx(b)) & mask(64) for a, b in rows], {"ref": "Python int"}

    return [
        make_int("int8_mul", "int8", "mul", 8, "int8_mul_core", 16, 16, g_mul8, "signed 8x8 -> 16"),
        make_int("int8_mac32", "int8", "mac", 8, "int8_mac32_core", 48, 32, g_mac8, "acc32 + int8*int8 (wrap)"),
        make_int("fixed32_add", "fixed32", "add", 32, "fix_add32", 64, 32, g_add(32), "32-bit two's complement adder"),
        make_int("fixed64_add", "fixed64", "add", 64, "fix_add64", 128, 64, g_add(64), "64-bit two's complement adder"),
        make_int("fixed32_mul", "fixed32", "mul", 32, "fix_mul32", 64, 64, g_mul32, "signed 32x32 -> 64 full product"),
    ]


# ---------------------------------------------------------------------------
# Assemble
# ---------------------------------------------------------------------------
def build_units():
    UNITS.clear()
    for F, lab in [(FP32, "fp32"), (FP16, "fp16"), (BF16, "bf16"), (FP8E4M3, "fp8_e4m3")]:
        for op in ("add", "mul", "mac", "fma"):
            add_unit(make_hf(F, lab, op))
    for n, es in [(32, 2), (16, 2), (16, 1), (8, 2)]:
        for op in ("add", "mul", "mac"):
            add_unit(make_paco(n, es, op))
    for n, es in [(32, 2), (16, 2), (16, 1), (8, 2), (8, 0)]:
        for op in ("add", "mul", "mac"):
            add_unit(make_own_posit(n, es, op))
    for n in (32, 16, 8):
        for u in make_quire_posit(n, 2):
            add_unit(u)
    add_unit(make_kulisch_fp(FP16, "fp16"))
    add_unit(make_kulisch_fp(BF16, "bf16"))
    add_unit(make_mx("int8"))
    add_unit(make_mx("fp8"))
    for u in int_units():
        add_unit(u)
    return UNITS
