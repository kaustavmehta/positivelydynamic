// md_common.hpp -- position/velocity storage policies and io shared by the MD engines.
#pragma once
#include "formats.hpp"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <memory>
#include <string>
#include <type_traits>
#include <vector>

// ------------------------------------------------------------------ position policies
struct PosBase {
    int n = 0; double L = 0; double vmax = 16.0;   // vmax: fixed-point velocity range (power of two)
    virtual ~PosBase() {}
    virtual void init(const std::vector<double>& x, const std::vector<double>& v) = 0;
    virtual void kick(const std::vector<double>& F, double c) = 0;     // v += F*c   (c = dt/(2m))
    virtual void drift(double dt) = 0;                                 // x += v*dt
    virtual void delta(int i, int j, double out[3]) const = 0;         // min-image x_i - x_j (exact value in this format)
    virtual void unwrapped(std::vector<double>& x) const = 0;
    virtual void velocities(std::vector<double>& v) const = 0;
    virtual void reverse() = 0;
    virtual bool bad() const = 0;
};

template<class T> struct FloatPos : PosBase {
    std::vector<T> x, v; std::vector<long> img; std::vector<double> off; T TL, THL;
    void init(const std::vector<double>& xu, const std::vector<double>& vv) override {
        x.resize(3 * n); v.resize(3 * n); img.assign(3 * n, 0); off.resize(3 * n);
        TL = T(L); THL = T(0.5 * L);
        for (int k = 0; k < 3 * n; ++k) {
            double w = xu[k] - L * std::floor(xu[k] / L);
            x[k] = T(w); v[k] = T(vv[k]);
            if (double(x[k]) >= L) { x[k] = x[k] - TL; }
            off[k] = xu[k] - w;   // integer multiple of L: unwrapped = x + (img*L + off)
        }
    }
    void kick(const std::vector<double>& F, double c) override {
        T h = T(c);
        for (int k = 0; k < 3 * n; ++k) v[k] = v[k] + T(F[k]) * h;
    }
    void drift(double dt) override {
        T d = T(dt);
        for (int k = 0; k < 3 * n; ++k) {
            x[k] = x[k] + v[k] * d;
            if (x[k] >= TL) { x[k] = x[k] - TL; img[k]++; }
            else if (x[k] < T(0)) { x[k] = x[k] + TL; img[k]--; }
        }
    }
    void delta(int i, int j, double out[3]) const override {
        for (int d = 0; d < 3; ++d) {
            T dd = x[3 * i + d] - x[3 * j + d];
            if (dd > THL) dd = dd - TL; else if (dd < -THL) dd = dd + TL;
            out[d] = double(dd);
        }
    }
    void unwrapped(std::vector<double>& xo) const override {
        xo.resize(3 * n); for (int k = 0; k < 3 * n; ++k) xo[k] = double(x[k]) + (double(img[k]) * L + off[k]);
    }
    void velocities(std::vector<double>& vo) const override {
        vo.resize(3 * n); for (int k = 0; k < 3 * n; ++k) vo[k] = double(v[k]);
    }
    void reverse() override { for (auto& a : v) a = -a; }
    bool bad() const override {
        for (int k = 0; k < 3 * n; ++k) if (!std::isfinite(double(v[k])) || !std::isfinite(double(x[k]))) return true;
        return false;
    }
};

// Fixed point: x in units of L/2^BITS stored unsigned (wrap = periodic boundary),
// v in units of vmax/2^(BITS-1) (range +-vmax). Increments rounded to nearest-even (symmetric,
// so the integrator is exactly time reversible).
template<int BITS> struct FixPos : PosBase {
    using W = std::conditional_t<BITS == 32, int32_t, int64_t>;
    using UW = std::conditional_t<BITS == 32, uint32_t, uint64_t>;
    std::vector<UW> x; std::vector<W> v; std::vector<__int128> disp; std::vector<double> x0;
    long double sx, sv; bool overflow = false;
    void init(const std::vector<double>& xu, const std::vector<double>& vv) override {
        sx = (long double)L / std::ldexp(1.0L, BITS);
        sv = (long double)vmax / std::ldexp(1.0L, BITS - 1);
        x.resize(3 * n); v.resize(3 * n); disp.assign(3 * n, 0); x0.resize(3 * n);
        for (int k = 0; k < 3 * n; ++k) {
            double w = xu[k] - L * std::floor(xu[k] / L);
            long double q = std::nearbyintl((long double)w / sx);
            x[k] = (UW)(unsigned __int128)(__int128)q;
            x0[k] = xu[k] - w + (double)((long double)x[k] * sx);   // the represented unwrapped start
            v[k] = (W)std::llrintl((long double)vv[k] / sv);
        }
    }
    void kick(const std::vector<double>& F, double cc) override {
        long double c = (long double)cc / sv;
        const long double lim = std::ldexp(1.0L, BITS - 1) - 1;
        for (int k = 0; k < 3 * n; ++k) {
            long double nv = (long double)v[k] + std::nearbyintl((long double)F[k] * c);
            if (!(std::fabs(nv) <= lim)) { overflow = true; nv = 0; }
            v[k] = (W)nv;
        }
    }
    void drift(double dt) override {
        long double c = sv * (long double)dt / sx;
        for (int k = 0; k < 3 * n; ++k) {
            __int128 d = (__int128)std::nearbyintl((long double)v[k] * c);
            x[k] = (UW)(x[k] + (UW)d); disp[k] += d;
        }
    }
    void delta(int i, int j, double out[3]) const override {
        for (int d = 0; d < 3; ++d) out[d] = (double)((long double)(W)(x[3 * i + d] - x[3 * j + d]) * sx);
    }
    void unwrapped(std::vector<double>& xo) const override {
        xo.resize(3 * n); for (int k = 0; k < 3 * n; ++k) xo[k] = x0[k] + (double)((long double)disp[k] * sx);
    }
    void velocities(std::vector<double>& vo) const override {
        vo.resize(3 * n); for (int k = 0; k < 3 * n; ++k) vo[k] = (double)((long double)v[k] * sv);
    }
    void reverse() override { for (auto& a : v) a = -a; }
    bool bad() const override { return overflow; }
};

static std::unique_ptr<PosBase> make_pos(const std::string& p) {
    if (p == "f64") return std::make_unique<FloatPos<double>>();
    if (p == "f32") return std::make_unique<FloatPos<float>>();
    if (p == "fix32") return std::make_unique<FixPos<32>>();
    if (p == "fix64") return std::make_unique<FixPos<64>>();
    fprintf(stderr, "unknown pos format %s\n", p.c_str()); exit(2);
}

// ------------------------------------------------------------------ io helpers
static std::vector<double> read_f64(const std::string& f) {
    std::ifstream in(f, std::ios::binary); std::vector<double> v;
    in.seekg(0, std::ios::end); size_t sz = in.tellg(); in.seekg(0);
    v.resize(sz / 8); in.read((char*)v.data(), sz); return v;
}
static std::map<std::string, std::string> parse(int argc, char** argv, int from) {
    std::map<std::string, std::string> a;
    for (int i = from; i < argc; ++i) {
        std::string k = argv[i];
        if (k.rfind("--", 0) == 0) { std::string key = k.substr(2); if (i + 1 < argc && std::string(argv[i + 1]).rfind("--", 0) != 0) a[key] = argv[++i]; else a[key] = "1"; }
    }
    return a;
}

