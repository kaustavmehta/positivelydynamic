// lj.cpp -- Lennard-Jones (shifted-force) NVE velocity-Verlet with emulated number formats.
//
//   position/velocity/integrator format : f64 | f32 | fix32 | fix64      (runtime)
//   force-evaluation (compute) format   : COMPUTE_TAG, chosen at compile time (-DCOMPUTE_TAG=...)
//   force accumulation                  : native | quire | fix64          (runtime)
//
// Determinism: single-threaded; pairs are visited in (i asc, j asc) order and only
// pairs with r^2 < rc^2 (tested in the compute format) contribute, so forces are a pure
// function of the stored positions, independent of neighbour-list rebuild history.
//
// Usage:
//   lj_<tag> run   --init FILE --box L --pos P --acc A --steps N --out_every K --out DIR [--reverse]
//   lj_<tag> force --frames FILE --n N --box L --pos P --acc A --out FILE
#include "md_common.hpp"
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <memory>
#include <string>
#include <sys/stat.h>
#include <vector>
#include <random>

#ifndef COMPUTE_TAG
#define COMPUTE_TAG f64
#endif
#define STR2(x) #x
#define STR(x) STR2(x)
#ifdef STORE_ONLY
#define SO_SUFFIX "_storeonly"
#else
#define SO_SUFFIX ""
#endif

#define SELECT_T(tag, type) using tag##_type = type;
FMT_LIST(SELECT_T)
#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
using C = CAT(COMPUTE_TAG, _type);

static constexpr double RC = 2.5;
static constexpr double SKIN = 0.3;
static constexpr double DT = 0.005;
static double DV_RC() { return 4.0 * (-12.0 * std::pow(RC, -13) + 6.0 * std::pow(RC, -7)); }

// ------------------------------------------------------------------ neighbour list (float64, structural only)
struct NList {
    std::vector<std::vector<int>> nb; std::vector<double> xref;
    void build(const PosBase& P) {
        P.unwrapped(xref);
        const int n = P.n; const double L = P.L, rl2 = (RC + SKIN) * (RC + SKIN);
        nb.assign(n, {});
        for (int i = 0; i < n; ++i) for (int j = i + 1; j < n; ++j) {
            double r2 = 0;
            for (int d = 0; d < 3; ++d) { double dd = xref[3 * i + d] - xref[3 * j + d]; dd -= L * std::nearbyint(dd / L); r2 += dd * dd; }
            if (r2 < rl2) nb[i].push_back(j);
        }
    }
    bool stale(const PosBase& P) const {
        std::vector<double> x; P.unwrapped(x);
        double m = 0;
        for (int i = 0; i < P.n; ++i) {
            double r2 = 0; for (int d = 0; d < 3; ++d) { double dd = x[3 * i + d] - xref[3 * i + d]; r2 += dd * dd; }
            m = std::max(m, r2);
        }
        return std::sqrt(m) > 0.5 * SKIN;
    }
};

// ------------------------------------------------------------------ force kernel in compute format C
#ifdef STORE_ONLY
// The known trap: cast to the low-precision format only on load/store, compute in double.
using CW = double;
static inline double in_round(double d) { return double(C(d)); }
#else
using CW = C;
static inline double in_round(double d) { return d; }
#endif
template<class AccIn>
static bool lj_forces(const PosBase& P, const NList& nl, std::vector<double>& F, std::vector<AccIn>& acc_unused) {
#ifdef STORE_ONLY
    using Acc = fmt::NativeAcc<double>;
    static std::vector<Acc> acc; acc.resize(acc_unused.size());
    using C = CW;
#else
    using Acc = AccIn;
    auto& acc = acc_unused;
#endif
    const int n = P.n;
    static const C one = C(1.0), c48 = C(48.0), c24 = C(24.0), rc2 = C(RC * RC), vpc = C(DV_RC());
    for (auto& a : acc) a.clear();
    double dd[3];
    for (int i = 0; i < n; ++i) {
        for (int j : nl.nb[i]) {
            P.delta(i, j, dd);
            C dx = C(in_round(dd[0])), dy = C(in_round(dd[1])), dz = C(in_round(dd[2]));
            C r2 = dx * dx + dy * dy + dz * dz;
            if (!(r2 < rc2)) continue;
            C r2i = one / r2;
            C r6i = r2i * r2i * r2i;
            C fs = r2i * r6i * (c48 * r6i - c24) + vpc * (one / fmt::f_sqrt(r2));
            acc[3 * i + 0].add_prod(fs, dx); acc[3 * j + 0].sub_prod(fs, dx);
            acc[3 * i + 1].add_prod(fs, dy); acc[3 * j + 1].sub_prod(fs, dy);
            acc[3 * i + 2].add_prod(fs, dz); acc[3 * j + 2].sub_prod(fs, dz);
        }
    }
    bool ok = true;
    F.resize(3 * n);
    for (int k = 0; k < 3 * n; ++k) { F[k] = in_round(double(acc[k].get())); if (!std::isfinite(F[k])) ok = false; }
    return ok;
}

template<class Acc>
static int run(std::map<std::string, std::string>& a) {
    auto init = read_f64(a["init"]);
    const int n = int(init.size() / 6);
    auto P = make_pos(a["pos"]); P->n = n; P->L = std::stod(a["box"]);
    std::vector<double> x0(init.begin(), init.begin() + 3 * n), v0(init.begin() + 3 * n, init.end());
    if (a.count("perturb")) {   // replica generation: tiny deterministic position perturbation
        std::mt19937_64 g(std::stoul(a["pseed"])); std::normal_distribution<double> nd(0.0, std::stod(a["perturb"]));
        for (auto& xx : x0) xx += nd(g);
    }
    P->init(x0, v0);
    const long steps = std::stol(a["steps"]); const long every = std::stol(a.count("out_every") ? a["out_every"] : "100");
    const bool reverse = a.count("reverse");
    std::string out = a["out"]; mkdir(out.c_str(), 0755);
    FILE* fr = fopen((out + "/frames.f64").c_str(), "wb");
    std::vector<double> buf;
    auto dump = [&]() { P->unwrapped(buf); fwrite(buf.data(), 8, buf.size(), fr); P->velocities(buf); fwrite(buf.data(), 8, buf.size(), fr); };
    NList nl; nl.build(*P);
    std::vector<Acc> acc(3 * n); std::vector<double> F;
    long unstable_step = -1; long rebuilds = 0;
    bool ok = lj_forces<Acc>(*P, nl, F, acc);
    dump();
    const long total = reverse ? 2 * steps : steps;
    for (long s = 1; s <= total && ok; ++s) {
        P->kick(F, 0.5 * DT);   // m = 1
        P->drift(DT);
        if (nl.stale(*P)) { nl.build(*P); rebuilds++; }
        ok = lj_forces<Acc>(*P, nl, F, acc);
        P->kick(F, 0.5 * DT);   // m = 1
        if (!ok || P->bad()) { ok = false; unstable_step = s; break; }
        if (reverse) {
            if (s == steps) { dump(); P->reverse(); }
            if (s == total) { P->reverse(); dump(); }   // re-negate so the final velocities are comparable to the start
        } else if (s % every == 0) dump();
    }
    fclose(fr);
    FILE* fm = fopen((out + "/meta.json").c_str(), "w");
    fprintf(fm, "{\"system\":\"lj\",\"n_atoms\":%d,\"box\":%.17g,\"dt\":%.17g,\"steps\":%ld,\"out_every\":%ld,"
                "\"pos\":\"%s\",\"compute\":\"%s%s\",\"acc\":\"%s\",\"reverse\":%s,\"unstable_step\":%ld,\"nlist_rebuilds\":%ld}\n",
            n, P->L, DT, steps, reverse ? steps : every, a["pos"].c_str(), STR(COMPUTE_TAG), SO_SUFFIX, Acc::name(), reverse ? "true" : "false",
            unstable_step, rebuilds);
    fclose(fm);
    return 0;
}

template<class Acc>
static int force_eval(std::map<std::string, std::string>& a) {
    auto fr = read_f64(a["frames"]); const int n = std::stoi(a["n"]); const double L = std::stod(a["box"]);
    const size_t nf = fr.size() / (3 * n);
    FILE* fo = fopen(a["out"].c_str(), "wb");
    std::vector<Acc> acc(3 * n); std::vector<double> F, v0(3 * n, 0.0);
    for (size_t f = 0; f < nf; ++f) {
        auto P = make_pos(a["pos"]); P->n = n; P->L = L;
        std::vector<double> x(fr.begin() + f * 3 * n, fr.begin() + (f + 1) * 3 * n);
        P->init(x, v0);
        NList nl; nl.build(*P);
        lj_forces<Acc>(*P, nl, F, acc);
        fwrite(F.data(), 8, F.size(), fo);
    }
    fclose(fo);
    return 0;
}

template<class T> struct Tag { using type = T; };

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "usage: see header\n"); return 2; }
    std::string mode = argv[1];
    if (mode != "run" && mode != "force") { fprintf(stderr, "unknown mode %s (expected run|force)\n", mode.c_str()); return 2; }
    auto a = parse(argc, argv, 2);
    std::string acc = a.count("acc") ? a["acc"] : "native";
    auto dispatch = [&](auto tag) -> int {
        using Acc = typename decltype(tag)::type;
        return mode == "run" ? run<Acc>(a) : force_eval<Acc>(a);
    };
    if (acc == "native") return dispatch(Tag<fmt::NativeAcc<C>>{});
    if (acc == "quire") return dispatch(Tag<fmt::QuireAcc<C>>{});
    if (acc == "fix64") return dispatch(Tag<fmt::Fix64Acc<C>>{});
    fprintf(stderr, "unknown acc %s\n", acc.c_str()); return 2;
}
