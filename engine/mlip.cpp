// mlip.cpp -- Behler-Parrinello-style radial MLIP (Cu) NVE velocity Verlet with emulated formats.
//
// Two numerical modes:
//  * full  : the entire force pipeline (geometry, descriptors, network forward+backward, force
//            assembly) runs in compute format C (compile-time, -DCOMPUTE_TAG=...) with
//            accumulation policy native | quire | fix64.
//  * quant : geometry/descriptors/elementwise in float32 (native accumulation); the four
//            network matrix-vector products (W1 x, W2 h1, W2^T g2, W1^T g1) use 8-bit (or other)
//            operands with scheme --nn {int8, mxint8, mxfp8, p8e0, p8e1, p8e2, fp8, bf16, fp16, p16e2, f32}
//            and accumulation --nnacc {exact, native}.  Bias, tanh and derivative products are float32.
//
// Usage:
//   mlip_<tag> run   --model F --init F --pos P --acc A [--nn Q --nnacc X] --steps N --out_every K --out DIR [--reverse]
//   mlip_<tag> force --model F --frames F --n N --box L --pos P --acc A [--nn Q --nnacc X] --out FILE
#include "md_common.hpp"
#include <universal/number/mxfloat/mxfloat.hpp>
#include <random>
#include <sys/stat.h>

#ifndef COMPUTE_TAG
#define COMPUTE_TAG f64
#endif
#define STR2(x) #x
#define STR(x) STR2(x)
#define SELECT_T(tag, type) using tag##_type = type;
FMT_LIST(SELECT_T)
#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
using C = CAT(COMPUTE_TAG, _type);
using namespace sw::universal;

static constexpr double SKIN = 0.5;   // Angstrom
static constexpr double MASS = 63.546; // amu (Cu)

// ------------------------------------------------------------------ model (float64 master copy)
struct Model {
    int K, H1, H2; double rc, eta;
    std::vector<double> Rs, mu, isig, W1, b1, W2, b2, w3; double b3;
    double amax_x, amax_h1, amax_g2, amax_g1;    // calibration (int8 static activation scales)
    void load(const std::string& f) {
        std::ifstream in(f); if (!in) { fprintf(stderr, "cannot open model %s\n", f.c_str()); exit(2); }
        in >> K >> H1 >> H2 >> rc >> eta;
        auto rd = [&](std::vector<double>& v, int n) { v.resize(n); for (auto& x : v) in >> x; };
        rd(Rs, K); rd(mu, K); rd(isig, K); rd(W1, H1 * K); rd(b1, H1); rd(W2, H2 * H1); rd(b2, H2); rd(w3, H2); in >> b3;
        in >> amax_x >> amax_h1 >> amax_g2 >> amax_g1;
        if (!in) { fprintf(stderr, "model file truncated\n"); exit(2); }
    }
};

// ------------------------------------------------------------------ neighbour list (structural, float64)
struct NList {
    std::vector<std::vector<int>> nb; std::vector<double> xref; double rl;
    void build(const PosBase& P, double rc) {
        rl = rc + SKIN; P.unwrapped(xref);
        const int n = P.n; const double L = P.L, rl2 = rl * rl;
        nb.assign(n, {});
        for (int i = 0; i < n; ++i) for (int j = i + 1; j < n; ++j) {
            double r2 = 0;
            for (int d = 0; d < 3; ++d) { double dd = xref[3 * i + d] - xref[3 * j + d]; dd -= L * std::nearbyint(dd / L); r2 += dd * dd; }
            if (r2 < rl2) nb[i].push_back(j);
        }
    }
    bool stale(const PosBase& P) const {
        std::vector<double> x; P.unwrapped(x); double m = 0;
        for (int i = 0; i < P.n; ++i) { double r2 = 0; for (int d = 0; d < 3; ++d) { double dd = x[3 * i + d] - xref[3 * i + d]; r2 += dd * dd; } m = std::max(m, r2); }
        return std::sqrt(m) > 0.5 * SKIN;
    }
};

// ------------------------------------------------------------------ generic force pipeline
// T: arithmetic type of geometry / descriptors / elementwise ops; Acc: accumulation policy for T.
// NN: functor providing  matvec(which, in, out)  for the 4 products, in type T.
template<class T, class Acc, class NN>
struct Pipeline {
    const Model& M; NN& nn;
    std::vector<T> Rs, mu, isig, b1, b2, w3;
    T one, two, half, pi_rc, mhpi_rc, eta, rc2;
    struct Pair { int i, j; T dx[3]; T rinv; std::vector<T> g, dg; };
    std::vector<Pair> pairs; std::vector<Acc> accG, accF; std::vector<T> dEdG;
    Pipeline(const Model& m, NN& n_) : M(m), nn(n_) {
        auto cv = [](const std::vector<double>& v) { std::vector<T> o(v.size()); for (size_t k = 0; k < v.size(); ++k) o[k] = T(v[k]); return o; };
        Rs = cv(M.Rs); mu = cv(M.mu); isig = cv(M.isig); b1 = cv(M.b1); b2 = cv(M.b2); w3 = cv(M.w3);
        one = T(1.0); two = T(2.0); half = T(0.5); pi_rc = T(M_PI / M.rc); mhpi_rc = T(-0.5 * M_PI / M.rc); eta = T(M.eta); rc2 = T(M.rc * M.rc);
    }
    bool forces(const PosBase& P, const NList& nl, std::vector<double>& F) {
        const int n = P.n, K = M.K, H1 = M.H1, H2 = M.H2;
        accG.resize(n * K); for (auto& a : accG) a.clear();
        pairs.clear();
        double dd[3];
        for (int i = 0; i < n; ++i) for (int j : nl.nb[i]) {
            P.delta(i, j, dd);
            T dx = T(dd[0]), dy = T(dd[1]), dz = T(dd[2]);
            T r2 = dx * dx + dy * dy + dz * dz;
            if (!(r2 < rc2)) continue;
            Pair p; p.i = i; p.j = j; p.dx[0] = dx; p.dx[1] = dy; p.dx[2] = dz;
            T r = fmt::f_sqrt(r2); p.rinv = one / r;
            T arg = pi_rc * r;
            T fc = half * (fmt::f_cos(arg) + one);
            T dfc = mhpi_rc * fmt::f_sin(arg);
            p.g.resize(K); p.dg.resize(K);
            for (int k = 0; k < K; ++k) {
                T t = r - Rs[k]; T a = eta * t; T b = a * t;
                T e = fmt::f_exp(T(-b));
                p.g[k] = e * fc;
                p.dg[k] = e * (dfc - two * a * fc);
                accG[i * K + k].add(p.g[k]); accG[j * K + k].add(p.g[k]);
            }
            pairs.push_back(std::move(p));
        }
        // network forward + backward per atom
        dEdG.assign(n * K, T(0));
        std::vector<T> x(K), z1(H1), h1(H1), z2(H2), h2(H2), g2(H2), g1(H1), t1(H1), gx(K);
        for (int i = 0; i < n; ++i) {
            for (int k = 0; k < K; ++k) x[k] = (accG[i * K + k].get() - mu[k]) * isig[k];
            nn.matvec(0, x, z1);                     // W1 x
            for (int j = 0; j < H1; ++j) h1[j] = fmt::f_tanh(T(z1[j] + b1[j]));
            nn.matvec(1, h1, z2);                    // W2 h1
            for (int j = 0; j < H2; ++j) { h2[j] = fmt::f_tanh(T(z2[j] + b2[j])); g2[j] = w3[j] * (one - h2[j] * h2[j]); }
            nn.matvec(2, g2, t1);                    // W2^T g2
            for (int j = 0; j < H1; ++j) g1[j] = t1[j] * (one - h1[j] * h1[j]);
            nn.matvec(3, g1, gx);                    // W1^T g1
            for (int k = 0; k < K; ++k) dEdG[i * K + k] = gx[k] * isig[k];
        }
        // force assembly
        accF.resize(3 * n); for (auto& a : accF) a.clear();
        Acc s;
        for (auto& p : pairs) {
            s.clear();
            for (int k = 0; k < K; ++k) s.add_prod(T(dEdG[p.i * K + k] + dEdG[p.j * K + k]), p.dg[k]);
            T c = s.get() * p.rinv;                  // dE/dr / r
            for (int d = 0; d < 3; ++d) { accF[3 * p.i + d].sub_prod(c, p.dx[d]); accF[3 * p.j + d].add_prod(c, p.dx[d]); }
        }
        bool ok = true; F.resize(3 * n);
        for (int k = 0; k < 3 * n; ++k) { F[k] = double(accF[k].get()); if (!std::isfinite(F[k])) ok = false; }
        return ok;
    }
};

// ------------------------------------------------------------------ NN matvec providers
// matrices: 0: W1 [H1 x K], 1: W2 [H2 x H1], 2: W2^T [H1 x H2], 3: W1^T [K x H1]
struct Mats {
    std::vector<double> m[4]; int rows[4], cols[4];
    explicit Mats(const Model& M) {
        m[0] = M.W1; rows[0] = M.H1; cols[0] = M.K;
        m[1] = M.W2; rows[1] = M.H2; cols[1] = M.H1;
        m[2].resize(M.H1 * M.H2); rows[2] = M.H1; cols[2] = M.H2;
        for (int a = 0; a < M.H2; ++a) for (int b = 0; b < M.H1; ++b) m[2][b * M.H2 + a] = M.W2[a * M.H1 + b];
        m[3].resize(M.K * M.H1); rows[3] = M.K; cols[3] = M.H1;
        for (int a = 0; a < M.H1; ++a) for (int b = 0; b < M.K; ++b) m[3][b * M.H1 + a] = M.W1[a * M.K + b];
    }
};

// full mode: weights rounded to T, accumulation with Acc
template<class T, class Acc> struct NNFull {
    std::vector<T> W[4]; int R[4], Cc[4];
    explicit NNFull(const Model& M) { Mats mt(M); for (int w = 0; w < 4; ++w) { R[w] = mt.rows[w]; Cc[w] = mt.cols[w]; W[w].resize(mt.m[w].size()); for (size_t k = 0; k < W[w].size(); ++k) W[w][k] = T(mt.m[w][k]); } }
    void matvec(int w, const std::vector<T>& in, std::vector<T>& out) {
        Acc a; for (int r = 0; r < R[w]; ++r) { a.clear(); for (int c = 0; c < Cc[w]; ++c) a.add_prod(W[w][r * Cc[w] + c], in[c]); out[r] = a.get(); }
    }
};

// quant mode (T = float): operand quantization schemes
enum class QS { INT8, MXINT8, MXFP8, P8E0, P8E1, P8E2, FP8, BF16, FP16, P16E2, F32, P8E0S, P8E1S, P8E2S };
static QS parse_qs(const std::string& s) {
    static const std::map<std::string, QS> m = {{"int8", QS::INT8}, {"mxint8", QS::MXINT8}, {"mxfp8", QS::MXFP8}, {"p8e0", QS::P8E0},
        {"p8e1", QS::P8E1}, {"p8e2", QS::P8E2}, {"fp8", QS::FP8}, {"bf16", QS::BF16}, {"fp16", QS::FP16}, {"p16e2", QS::P16E2}, {"f32", QS::F32},
        {"p8e0s", QS::P8E0S}, {"p8e1s", QS::P8E1S}, {"p8e2s", QS::P8E2S}};
    auto it = m.find(s); if (it == m.end()) { fprintf(stderr, "unknown nn scheme %s\n", s.c_str()); exit(2); } return it->second;
}

// scalar element formats: quantize a float to format value (as float, exact) and native add/mul in format
template<class Q> struct ElemOps {
    static float q(float x) { return float(Q(x)); }
    static float dot_native(const float* w, const float* v, int n) { Q s(0); for (int i = 0; i < n; ++i) s = s + Q(w[i]) * Q(v[i]); return float(s); }
};
using e4m3s = sw::universal::e4m3_saturating;
static float q_fp8(float x) { e4m3s e; e.from_float(x); return e.to_float(); }

struct NNQuant {
    QS qs; bool exact; const Model& M; Mats mt;
    std::vector<float> Wq[4];                        // dequantized weights (values exactly representable)
    std::vector<float> wscale[4];                    // int8 per-row scale
    std::vector<int8_t> Wi[4];                       // int8 codes
    std::vector<mxint8> Wmxi[4]; std::vector<mxfp8> Wmxf[4];
    float ascale[4];                                 // int8 static activation scales per product input
    NNQuant(const Model& m, QS q, bool ex) : qs(q), exact(ex), M(m), mt(m) {
        const double am[4] = {M.amax_x, M.amax_h1, M.amax_g2, M.amax_g1};
        for (int w = 0; w < 4; ++w) {
            int R = mt.rows[w], Cc = mt.cols[w]; auto& src = mt.m[w];
            Wq[w].assign(R * Cc, 0.f); ascale[w] = float(am[w] / 127.0);
            if (qs == QS::INT8) {
                wscale[w].resize(R); Wi[w].resize(R * Cc);
                for (int r = 0; r < R; ++r) {
                    double mx = 0; for (int c = 0; c < Cc; ++c) mx = std::max(mx, std::fabs(src[r * Cc + c]));
                    float s = float(mx / 127.0); wscale[w][r] = s;
                    for (int c = 0; c < Cc; ++c) { int code = (int)std::nearbyint(float(src[r * Cc + c]) / s); code = std::clamp(code, -127, 127); Wi[w][r * Cc + c] = (int8_t)code; Wq[w][r * Cc + c] = code * s; }
                }
            } else if (qs == QS::MXINT8 || qs == QS::MXFP8) {
                if (Cc > 32) { fprintf(stderr, "MX: reduction dim > 32 unsupported\n"); exit(2); }
                for (int r = 0; r < R; ++r) {
                    float row[32] = {0}; for (int c = 0; c < Cc; ++c) row[c] = float(src[r * Cc + c]);
                    if (qs == QS::MXINT8) { mxint8 b; b.quantize(row, Cc); Wmxi[w].push_back(b); for (int c = 0; c < Cc; ++c) Wq[w][r * Cc + c] = b[c]; }
                    else { mxfp8 b; b.quantize(row, Cc); Wmxf[w].push_back(b); for (int c = 0; c < Cc; ++c) Wq[w][r * Cc + c] = b[c]; }
                }
            } else if (scaled()) {
                wscale[w].resize(R); ascale[w] = pow2_floor(float(am[w]));
                for (int r = 0; r < R; ++r) {
                    double mx = 0; for (int c = 0; c < Cc; ++c) mx = std::max(mx, std::fabs(src[r * Cc + c]));
                    float sr = pow2_floor(float(mx)); wscale[w][r] = sr;
                    for (int c = 0; c < Cc; ++c) Wq[w][r * Cc + c] = sr * qelem(float(src[r * Cc + c]) / sr);
                }
            } else {
                for (size_t k = 0; k < src.size(); ++k) Wq[w][k] = qelem(float(src[k]));
            }
        }
    }
    bool scaled() const { return qs == QS::P8E0S || qs == QS::P8E1S || qs == QS::P8E2S; }
    static float pow2_floor(float x) { return x > 0 ? std::ldexp(1.0f, std::ilogb(x)) : 1.0f; }   // power of two: scaling is exact
    float qelem(float x) const {
        switch (qs) {
            case QS::P8E0: case QS::P8E0S: return ElemOps<fmt::p8e0_t>::q(x);
            case QS::P8E1: case QS::P8E1S: return ElemOps<fmt::p8e1_t>::q(x);
            case QS::P8E2: case QS::P8E2S: return ElemOps<fmt::p8e2_t>::q(x);
            case QS::FP8: return q_fp8(x);
            case QS::BF16: return ElemOps<fmt::bf16_t>::q(x);
            case QS::FP16: return ElemOps<fmt::fp16_t>::q(x);
            case QS::P16E2: return ElemOps<fmt::p16e2_t>::q(x);
            default: return x;
        }
    }
    float dot_native(const float* w, const float* v, int n) const {
        switch (qs) {
            case QS::P8E0: case QS::P8E0S: return ElemOps<fmt::p8e0_t>::dot_native(w, v, n);
            case QS::P8E1: case QS::P8E1S: return ElemOps<fmt::p8e1_t>::dot_native(w, v, n);
            case QS::P8E2: case QS::P8E2S: return ElemOps<fmt::p8e2_t>::dot_native(w, v, n);
            case QS::BF16: return ElemOps<fmt::bf16_t>::dot_native(w, v, n);
            case QS::FP16: return ElemOps<fmt::fp16_t>::dot_native(w, v, n);
            case QS::P16E2: return ElemOps<fmt::p16e2_t>::dot_native(w, v, n);
            case QS::FP8: { float s = 0; for (int i = 0; i < n; ++i) s = q_fp8(s + q_fp8(w[i] * v[i])); return s; }
            default: { float s = 0; for (int i = 0; i < n; ++i) s = s + w[i] * v[i]; return s; }
        }
    }
    static float dot_exact_quire(const float* w, const float* v, int n) {   // Universal quire<float>: exact sum, one rounding to float
        quire<float> q; for (int i = 0; i < n; ++i) q += quire_mul(w[i], v[i]); return quire_resolve(q);
    }
    // 128-bit Kulisch accumulator for 8-bit operands (posit8 es<=2: |x| in [2^-24, 2^24]; fp8 E4M3: [2^-9, 448]):
    // every product is an exact double and a multiple of 2^-48 with magnitude < 2^49, so a sum of <= 64
    // products is exact in a signed 128-bit integer with LSB 2^-48 (this is the posit8 quire width of the
    // 2022 standard). One correctly rounded int128 -> float conversion at the end. Verified bitwise against
    // dot_exact_quire in engine/tests/kulisch128_check.cpp.
    static float dot_exact_k128(const float* w, const float* v, int n) {
        __int128 q = 0;
        for (int i = 0; i < n; ++i) q += (__int128)(std::ldexp(double(w[i]) * double(v[i]), 48));
        return std::ldexp((float)q, -48);
    }
    // exact MX block dot on element codes: MXINT8 -> int32 sum (|sum| < 2^20, exact in float), MXFP8 -> 128-bit
    // fixed point (E4M3 products are multiples of 2^-18); then one multiply by the two power-of-two scales.
    template<class B> static float mx_exact(const B& a, const B& b, int n) {
        const float sc = a.scale().to_float() * b.scale().to_float();
        if constexpr (std::is_same_v<B, mxint8>) {
            int32_t s = 0; for (int i = 0; i < n; ++i) s += int32_t(a.element(i)) * int32_t(b.element(i));
            return float(s) * sc;
        } else {
            float ea[32], eb[32]; for (int i = 0; i < n; ++i) { ea[i] = a.element(i).to_float(); eb[i] = b.element(i).to_float(); }
            return dot_exact_k128(ea, eb, n) * sc;
        }
    }
    bool k128() const { return qs == QS::P8E0 || qs == QS::P8E1 || qs == QS::P8E2 || qs == QS::FP8 || scaled(); }
    float dot_exact(const float* w, const float* v, int n) const { return k128() ? dot_exact_k128(w, v, n) : dot_exact_quire(w, v, n); }
    void matvec(int w, const std::vector<float>& in, std::vector<float>& out) {
        const int R = mt.rows[w], Cc = mt.cols[w];
        float vq[64];
        if (qs == QS::INT8) {
            const float s = ascale[w];
            int vi[64];
            for (int c = 0; c < Cc; ++c) { int code = (int)std::nearbyint(in[c] / s); vi[c] = std::clamp(code, -127, 127); }
            for (int r = 0; r < R; ++r) {
                int32_t acc = 0; for (int c = 0; c < Cc; ++c) acc += int32_t(Wi[w][r * Cc + c]) * vi[c];   // int32 accumulation (exact)
                out[r] = float(acc) * (wscale[w][r] * s);
            }
            return;
        }
        if (qs == QS::MXINT8 || qs == QS::MXFP8) {
            float row[32] = {0}; for (int c = 0; c < Cc; ++c) row[c] = in[c];
            if (qs == QS::MXINT8) {
                mxint8 b; b.quantize(row, Cc);
                for (int c = 0; c < Cc; ++c) vq[c] = b[c];
                for (int r = 0; r < R; ++r) out[r] = exact ? mx_exact(Wmxi[w][r], b, Cc) : Wmxi[w][r].dot(b);
            } else {
                mxfp8 b; b.quantize(row, Cc);
                for (int c = 0; c < Cc; ++c) vq[c] = b[c];
                for (int r = 0; r < R; ++r) out[r] = exact ? mx_exact(Wmxf[w][r], b, Cc) : Wmxf[w][r].dot(b);
            }
            return;
        }
        if (scaled()) {   // codes are posits of (value / pow2 scale); the native sum runs on the codes, then is rescaled exactly
            const float sa = ascale[w]; float wc[64];
            for (int c = 0; c < Cc; ++c) vq[c] = qelem(in[c] / sa);
            for (int r = 0; r < R; ++r) {
                const float sr = wscale[w][r];
                for (int c = 0; c < Cc; ++c) wc[c] = Wq[w][r * Cc + c] / sr;
                out[r] = (exact ? dot_exact(wc, vq, Cc) : dot_native(wc, vq, Cc)) * (sr * sa);
            }
            return;
        }
        for (int c = 0; c < Cc; ++c) vq[c] = qelem(in[c]);
        for (int r = 0; r < R; ++r) out[r] = exact ? dot_exact(&Wq[w][r * Cc], vq, Cc) : dot_native(&Wq[w][r * Cc], vq, Cc);
    }
};

// ------------------------------------------------------------------ driver
static std::map<std::string, std::string> A;
struct ForceFn { virtual bool operator()(const PosBase&, const NList&, std::vector<double>&) = 0; virtual ~ForceFn() {} };
template<class T, class Acc, class NN> struct ForceImpl : ForceFn {
    NN nn; Pipeline<T, Acc, NN> pl;
    template<class... Args> ForceImpl(const Model& M, Args... args) : nn(M, args...), pl(M, nn) {}
    bool operator()(const PosBase& P, const NList& nl, std::vector<double>& F) override { return pl.forces(P, nl, F); }
};

static std::unique_ptr<ForceFn> make_force(const Model& M, std::string& label) {
    std::string acc = A.count("acc") ? A["acc"] : "native";
    if (A.count("nn")) {
        bool ex = (A.count("nnacc") ? A["nnacc"] : "exact") == "exact";
        label = std::string("{\"mode\":\"quant\",\"geometry\":\"f32\",\"nn\":\"") + A["nn"] + "\",\"nnacc\":\"" + (ex ? "exact" : "native") + "\"}";
        return std::make_unique<ForceImpl<float, fmt::NativeAcc<float>, NNQuant>>(M, parse_qs(A["nn"]), ex);
    }
    label = std::string("{\"mode\":\"full\",\"compute\":\"") + STR(COMPUTE_TAG) + "\",\"acc\":\"" + acc + "\"}";
    if (acc == "native") return std::make_unique<ForceImpl<C, fmt::NativeAcc<C>, NNFull<C, fmt::NativeAcc<C>>>>(M);
    if (acc == "quire") return std::make_unique<ForceImpl<C, fmt::QuireAcc<C>, NNFull<C, fmt::QuireAcc<C>>>>(M);
    if (acc == "fix64") return std::make_unique<ForceImpl<C, fmt::Fix64Acc<C>, NNFull<C, fmt::Fix64Acc<C>>>>(M);
    fprintf(stderr, "unknown acc\n"); exit(2);
}

static int run() {
    Model M; M.load(A["model"]);
    auto init = read_f64(A["init"]);                 // [box, pos(3n), vel(3n)]
    const int n = int((init.size() - 1) / 6);
    auto P = make_pos(A["pos"]); P->n = n; P->L = init[0]; P->vmax = 1.0;   // |v| < 1 A/ase-time
    std::vector<double> x0(init.begin() + 1, init.begin() + 1 + 3 * n), v0(init.begin() + 1 + 3 * n, init.end());
    if (A.count("perturb")) { std::mt19937_64 g(std::stoul(A["pseed"])); std::normal_distribution<double> nd(0.0, std::stod(A["perturb"])); for (auto& xx : x0) xx += nd(g); }
    P->init(x0, v0);
    const double dt = std::stod(A["dt"]);
    const long steps = std::stol(A["steps"]), every = std::stol(A.count("out_every") ? A["out_every"] : "50");
    const bool reverse = A.count("reverse");
    std::string label; auto ff = make_force(M, label);
    std::string out = A["out"]; mkdir(out.c_str(), 0755);
    FILE* fr = fopen((out + "/frames.f64").c_str(), "wb"); std::vector<double> buf;
    auto dump = [&]() { P->unwrapped(buf); fwrite(buf.data(), 8, buf.size(), fr); P->velocities(buf); fwrite(buf.data(), 8, buf.size(), fr); };
    NList nl; nl.build(*P, M.rc);
    std::vector<double> F; long unstable = -1, rebuilds = 0;
    bool ok = (*ff)(*P, nl, F); dump();
    const double c = 0.5 * dt / MASS; const long total = reverse ? 2 * steps : steps;
    for (long s = 1; s <= total && ok; ++s) {
        P->kick(F, c); P->drift(dt);
        if (nl.stale(*P)) { nl.build(*P, M.rc); rebuilds++; }
        ok = (*ff)(*P, nl, F);
        P->kick(F, c);
        if (!ok || P->bad()) { unstable = s; break; }
        if (reverse) { if (s == steps) { dump(); P->reverse(); } if (s == total) { P->reverse(); dump(); } }
        else if (s % every == 0) dump();
    }
    fclose(fr);
    FILE* fm = fopen((out + "/meta.json").c_str(), "w");
    fprintf(fm, "{\"system\":\"mlip_cu\",\"n_atoms\":%d,\"box\":%.17g,\"dt\":%.17g,\"steps\":%ld,\"out_every\":%ld,\"pos\":\"%s\",\"numerics\":%s,"
                "\"reverse\":%s,\"unstable_step\":%ld,\"nlist_rebuilds\":%ld}\n",
            n, P->L, dt, steps, reverse ? steps : every, A["pos"].c_str(), label.c_str(), reverse ? "true" : "false", unstable, rebuilds);
    fclose(fm);
    return 0;
}

static int force_eval() {
    Model M; M.load(A["model"]);
    auto fr = read_f64(A["frames"]); const int n = std::stoi(A["n"]);
    const size_t per = 1 + 3 * n, nf = fr.size() / per;     // each frame: [box, pos(3n)]
    std::string label; auto ff = make_force(M, label);
    FILE* fo = fopen(A["out"].c_str(), "wb"); std::vector<double> F, v0(3 * n, 0.0);
    for (size_t f = 0; f < nf; ++f) {
        auto P = make_pos(A["pos"]); P->n = n; P->L = fr[f * per]; P->vmax = 1.0;
        std::vector<double> x(fr.begin() + f * per + 1, fr.begin() + (f + 1) * per);
        P->init(x, v0); NList nl; nl.build(*P, M.rc);
        (*ff)(*P, nl, F); fwrite(F.data(), 8, F.size(), fo);
    }
    fclose(fo);
    return 0;
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "usage: see header\n"); return 2; }
    std::string mode = argv[1]; A = parse(argc, argv, 2);
    if (mode == "run") return run();
    if (mode == "force") return force_eval();
    fprintf(stderr, "unknown mode %s (expected run|force)\n", mode.c_str()); return 2;
}
