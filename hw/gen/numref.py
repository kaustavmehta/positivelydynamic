"""Exact (rational) reference models for posits and IEEE-style binary floats.

Everything here works on Python Fractions, so results are exact before the
single final rounding.  These models are cross-checked against the Universal
library (posits) and numpy / ml_dtypes (floats) by verify.py.
"""
from fractions import Fraction
import math

NAR = "NaR"

# ----------------------------------------------------------------------------
# posits (Posit Standard 2022 semantics; es is a parameter)
# ----------------------------------------------------------------------------

def posit_decode(bits, n, es):
    """Return Fraction value, or NAR."""
    bits &= (1 << n) - 1
    if bits == 0:
        return Fraction(0)
    if bits == 1 << (n - 1):
        return NAR
    neg = bits >> (n - 1)
    if neg:
        bits = (-bits) & ((1 << n) - 1)
    # bits now positive; scan regime from bit n-2
    s = [(bits >> i) & 1 for i in range(n - 2, -1, -1)]  # n-1 bits after sign
    r0 = s[0]
    m = 1
    while m < len(s) and s[m] == r0:
        m += 1
    k = (m - 1) if r0 == 1 else -m
    rest = s[m + 1:]  # skip regime terminator (if present)
    ebits = rest[:es]
    ebits = ebits + [0] * (es - len(ebits))
    e = 0
    for b in ebits:
        e = (e << 1) | b
    fbits = rest[es:]
    f = Fraction(0)
    for i, b in enumerate(fbits):
        if b:
            f += Fraction(1, 1 << (i + 1))
    scale = k * (1 << es) + e
    v = (1 + f) * (Fraction(2) ** scale)
    return -v if neg else v


def posit_maxpos_scale(n, es):
    return (n - 2) * (1 << es)


def posit_round(x, n, es):
    """Round Fraction x (or NAR) to posit<n,es> bits, Standard-2022 rules:
    round-to-nearest-even on the encoding, never rounds to 0 or NaR (saturates
    to +-minpos / +-maxpos)."""
    if x is NAR:
        return 1 << (n - 1)
    if x == 0:
        return 0
    neg = x < 0
    a = -x if neg else x
    maxs = posit_maxpos_scale(n, es)
    L = n - 1
    if a >= Fraction(2) ** maxs:
        enc = (1 << L) - 1
    elif a <= Fraction(2) ** (-maxs):
        enc = 1
    else:
        s = floor_log2(a)
        k = s >> es  # floor division
        e = s - (k << es)
        f = a / (Fraction(2) ** s) - 1  # [0,1)
        if k >= 0:
            rlen = k + 2
            rval = ((1 << (k + 1)) - 1) << 1  # k+1 ones then 0
        else:
            rlen = -k + 1
            rval = 1  # -k zeros then 1
        head = (rval << es) | e          # integer with rlen+es bits
        hlen = rlen + es
        v = head + f                      # bit string as a number, binary point after hlen bits
        val = v * (Fraction(2) ** (L - hlen))
        t = math.floor(val)
        rem = val - t
        if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and (t & 1)):
            t += 1
        enc = min(max(t, 1), (1 << L) - 1)
    return ((-enc) & ((1 << n) - 1)) if neg else enc


def floor_log2(a):
    """floor(log2(a)) for positive Fraction a, exact."""
    p, q = a.numerator, a.denominator
    s = p.bit_length() - q.bit_length()
    # adjust
    if s >= 0:
        if p < (q << s):
            s -= 1
    else:
        if (p << (-s)) < q:
            s -= 1
    return s


# ----------------------------------------------------------------------------
# IEEE-style binary floats with parameters (w = exponent bits, t = trailing
# significand bits).  'fn' variants (OCP E4M3FN) have no infinities and a
# single NaN mantissa pattern; max exponent field is usable.
# ----------------------------------------------------------------------------

class FFmt:
    def __init__(self, name, w, t, fn=False):
        self.name, self.w, self.t, self.fn = name, w, t, fn
        self.bias = (1 << (w - 1)) - 1
        self.nbits = 1 + w + t
        self.emin = 1 - self.bias
        if fn:
            # E4M3FN: exponent field all-ones is normal except mantissa all-ones (NaN)
            self.emax = (1 << w) - 1 - self.bias
            self.maxfin = (Fraction(2) - Fraction(2, 1 << t)) * (Fraction(2) ** self.emax)
        else:
            self.emax = (1 << w) - 2 - self.bias
            self.maxfin = (Fraction(2) - Fraction(1, 1 << t)) * (Fraction(2) ** self.emax)


FP32 = FFmt("fp32", 8, 23)
FP16 = FFmt("fp16", 5, 10)
BF16 = FFmt("bf16", 8, 7)
FP8E4M3 = FFmt("fp8e4m3", 4, 3)          # IEEE-style (has inf; max 240)
FP8E4M3FN = FFmt("fp8e4m3fn", 4, 3, fn=True)  # OCP / MX element type (max 448)

NAN = "NaN"
PINF = "+inf"
NINF = "-inf"


def f_decode(bits, F):
    t, w = F.t, F.w
    sign = (bits >> (F.nbits - 1)) & 1
    ef = (bits >> t) & ((1 << w) - 1)
    m = bits & ((1 << t) - 1)
    if F.fn:
        if ef == (1 << w) - 1 and m == (1 << t) - 1:
            return NAN
    else:
        if ef == (1 << w) - 1:
            if m:
                return NAN
            return NINF if sign else PINF
    if ef == 0:
        v = Fraction(m, 1 << t) * (Fraction(2) ** F.emin)
    else:
        v = (1 + Fraction(m, 1 << t)) * (Fraction(2) ** (ef - F.bias))
    if sign:
        v = -v
        if v == 0:
            return "-0"
    return v


def f_value(x):
    """map '-0' to Fraction 0 for arithmetic"""
    return Fraction(0) if x == "-0" else x


def f_round(x, F, neg_zero=False):
    """Round exact Fraction to format F with RNE, subnormals, overflow->inf.
    neg_zero chooses the sign of an exact zero result."""
    if x == NAN:
        return ((1 << F.w) - 1) << F.t | (1 << (F.t - 1)) if not F.fn else (1 << (F.nbits - 1)) - 1
    if x in (PINF, NINF):
        s = 1 if x == NINF else 0
        return (s << (F.nbits - 1)) | (((1 << F.w) - 1) << F.t)
    if x == 0:
        return (1 << (F.nbits - 1)) if neg_zero else 0
    sign = 1 if x < 0 else 0
    a = -x if sign else x
    e = floor_log2(a)
    if e < F.emin:
        e = F.emin
    # quantum
    q = Fraction(2) ** (e - F.t)
    val = a / q
    r = math.floor(val)
    rem = val - r
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and (r & 1)):
        r += 1
    # r is integer significand in units of 2^(e-t); may be 2^(t+1) after carry
    if r == 0:
        return sign << (F.nbits - 1)
    if r >= (1 << (F.t + 1)):
        r >>= 1
        e += 1
    if r < (1 << F.t):
        ef = 0  # subnormal
        m = r
    else:
        ef = e + F.bias
        m = r - (1 << F.t)
    mag = (ef << F.t) | m
    if F.fn:
        if ef > (1 << F.w) - 1 or (ef == (1 << F.w) - 1 and m == (1 << F.t) - 1):
            # OCP FN: overflow -> NaN (non-saturating conversion)
            return (sign << (F.nbits - 1)) | ((1 << (F.nbits - 1)) - 1)
    else:
        if ef >= (1 << F.w) - 1:
            mag = ((1 << F.w) - 1) << F.t  # inf
    return (sign << (F.nbits - 1)) | mag


def f_is_nan(bits, F):
    return f_decode(bits, F) == NAN


def _sgnzero(v):
    return v == "-0"


def f_add(a, b, F):
    x, y = f_decode(a, F), f_decode(b, F)
    return f_round_op_add(x, y, F)


def f_round_op_add(x, y, F):
    if x == NAN or y == NAN:
        return f_round(NAN, F)
    if x in (PINF, NINF) or y in (PINF, NINF):
        if x in (PINF, NINF) and y in (PINF, NINF) and x != y:
            return f_round(NAN, F)
        return f_round(x if x in (PINF, NINF) else y, F)
    s = f_value(x) + f_value(y)
    if s == 0:
        # RNE: exact zero sum is +0 unless both operands are -0
        nz = _sgnzero(x) and _sgnzero(y)
        return f_round(Fraction(0), F, neg_zero=nz)
    return f_round(s, F)


def _sign_of(v):
    if v == "-0" or v == NINF:
        return 1
    if v == PINF:
        return 0
    return 1 if v < 0 else 0


def f_mul_exact(x, y):
    """exact product as Fraction / inf / NaN / signed zero marker"""
    if x == NAN or y == NAN:
        return NAN
    sx, sy = _sign_of(x), _sign_of(y)
    xinf, yinf = x in (PINF, NINF), y in (PINF, NINF)
    if xinf or yinf:
        if (not xinf and f_value(x) == 0) or (not yinf and f_value(y) == 0):
            return NAN
        return NINF if sx ^ sy else PINF
    p = f_value(x) * f_value(y)
    if p == 0:
        return "-0" if sx ^ sy else Fraction(0)
    return p


def f_mul(a, b, F):
    p = f_mul_exact(f_decode(a, F), f_decode(b, F))
    if p == "-0":
        return f_round(Fraction(0), F, neg_zero=True)
    return f_round(p, F)


def f_fma(a, b, c, F):
    """a*b+c with a single rounding"""
    p = f_mul_exact(f_decode(a, F), f_decode(b, F))
    z = f_decode(c, F)
    if p == NAN or z == NAN:
        return f_round(NAN, F)
    if p in (PINF, NINF) or z in (PINF, NINF):
        if p in (PINF, NINF) and z in (PINF, NINF) and p != z:
            return f_round(NAN, F)
        return f_round(p if p in (PINF, NINF) else z, F)
    s = f_value(p) + f_value(z)
    if s == 0:
        if f_value(p) == 0 and f_value(z) == 0:
            nz = _sign_of(p) == 1 and _sign_of(z) == 1
        else:
            nz = False
        return f_round(Fraction(0), F, neg_zero=nz)
    return f_round(s, F)
