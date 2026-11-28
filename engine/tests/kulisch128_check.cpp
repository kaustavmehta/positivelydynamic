// Bitwise check: 128-bit fixed-point exact accumulator == Universal quire<float> for 8-bit operand dot products.
#define main mlip_main
#include "../mlip.cpp"
#undef main
int main() {
    std::mt19937_64 g(99); long bad = 0, tot = 0;
    for (auto q : {QS::P8E0, QS::P8E1, QS::P8E2, QS::FP8}) {
        for (int t = 0; t < 200000; ++t) {
            int n = 1 + int(g() % 32); float w[32], v[32];
            for (int i = 0; i < n; ++i) {
                auto rnd = [&]() -> float {
                    if (q == QS::FP8) { e4m3s e; e.setbits(unsigned(g() & 0xff)); float f = e.to_float(); return std::isfinite(f) ? f : 1.0f; }
                    unsigned b = unsigned(g() & 0xff); if (b == 0x80) b = 0x40;
                    if (q == QS::P8E0) { fmt::p8e0_t p; p.setbits(b); return float(p); }
                    if (q == QS::P8E1) { fmt::p8e1_t p; p.setbits(b); return float(p); }
                    fmt::p8e2_t p; p.setbits(b); return float(p); };
                w[i] = rnd(); v[i] = rnd();
            }
            float a = NNQuant::dot_exact_k128(w, v, n), b = NNQuant::dot_exact_quire(w, v, n);
            if (!(a == b) && !(std::isnan(a) && std::isnan(b))) bad++;
            tot++;
        }
    }
    // MX exact-on-codes vs quire<float> on the dequantized values
    long mbad = 0, mtot = 0; std::normal_distribution<float> nd(0.f, 1.f);
    for (int t = 0; t < 100000; ++t) {
        int n = 1 + int(g() % 32); float x[32] = {0}, y[32] = {0}; float sx = std::exp2(float(int(g() % 20) - 10)), sy = std::exp2(float(int(g() % 20) - 10));
        for (int i = 0; i < n; ++i) { x[i] = nd(g) * sx; y[i] = nd(g) * sy; }
        mxint8 a, b; a.quantize(x, n); b.quantize(y, n); mxfp8 c, d; c.quantize(x, n); d.quantize(y, n);
        float da[32], db[32], dc[32], dd[32]; for (int i = 0; i < n; ++i) { da[i] = a[i]; db[i] = b[i]; dc[i] = c[i]; dd[i] = d[i]; }
        mbad += NNQuant::mx_exact(a, b, n) != NNQuant::dot_exact_quire(da, db, n);
        mbad += NNQuant::mx_exact(c, d, n) != NNQuant::dot_exact_quire(dc, dd, n);
        mtot += 2;
    }
    printf("MX exact-on-codes vs universal quire<float>: %ld block dots, mismatches %ld\n", mtot, mbad);
    bad += mbad;
    printf("kulisch128 vs universal quire<float>: %ld dot products (n<=32, posit8 e0/e1/e2 and fp8 full ranges), mismatches %ld\n", tot, bad);
    return bad ? 1 : 0;
}
