// formats.hpp -- number-format adapters for the emulation engine.
//
// Every arithmetic operation in a format-typed expression is rounded to that
// format: the posit and small-float types are stillwater-sc/universal types
// whose operators are correctly rounded per operation; float/double are native
// IEEE types (compiled with -ffp-contract=off so no FMA contraction occurs).
// Elementary functions (sqrt, exp, tanh) are evaluated in double on the exact
// operand value and rounded once to the format (i.e. modelled as correctly
// rounded library functions -- an optimistic assumption, see report).
#pragma once
#include <cmath>
#include <cstdint>
#include <string>
#include <universal/number/posit/posit.hpp>
#include <universal/number/cfloat/cfloat.hpp>
#include <universal/native/fdp.hpp>

namespace fmt {
using namespace sw::universal;

using fp16_t = cfloat<16, 5, uint16_t, true, false, false>;   // IEEE binary16, subnormals, inf/NaN
using bf16_t = cfloat<16, 8, uint16_t, true, false, false>;   // bfloat16
using fp8e4m3_t = cfloat<8, 4, uint8_t, true, false, false>;  // (IEEE-style E4M3; not OCP E4M3FN, unused by default)
using p32e2_t = posit<32, 2>;
using p16e2_t = posit<16, 2>;
using p16e1_t = posit<16, 1>;
using p8e2_t  = posit<8, 2>;
using p8e1_t  = posit<8, 1>;
using p8e0_t  = posit<8, 0>;

template<class T> inline double to_d(const T& x) { return double(x); }
template<class T> inline T from_d(double x) { return T(x); }

template<class T> inline T f_sqrt(const T& x) { return T(std::sqrt(double(x))); }
template<> inline float f_sqrt<float>(const float& x) { return std::sqrt(x); }
template<> inline double f_sqrt<double>(const double& x) { return std::sqrt(x); }
template<class T> inline T f_exp(const T& x) { return T(std::exp(double(x))); }
template<class T> inline T f_tanh(const T& x) { return T(std::tanh(double(x))); }
template<class T> inline T f_cos(const T& x) { return T(std::cos(double(x))); }
template<class T> inline T f_sin(const T& x) { return T(std::sin(double(x))); }

template<class T> inline bool is_bad(const T& x) { double d = double(x); return !std::isfinite(d); }

// ---------------------------------------------------------------- accumulators
// Native: s <- round(s + round(a*b))  (two roundings per term, order dependent)
template<class T> struct NativeAcc {
    T s{0};
    inline void clear() { s = T(0); }
    inline void add_prod(const T& a, const T& b) { s = s + a * b; }
    inline void sub_prod(const T& a, const T& b) { s = s - a * b; }
    inline void add(const T& a) { s = s + a; }
    inline T get() const { return s; }
    static const char* name() { return "native"; }
};

// Quire / Kulisch: exact accumulation of exact products, one rounding at get().
template<class T> struct QuireAcc {
    quire<T> q;
    inline void clear() { q.clear(); }
    inline void add_prod(const T& a, const T& b) { q += quire_mul(a, b); }
    inline void sub_prod(const T& a, const T& b) { q += quire_mul(T(-a), b); }
    inline void add(const T& a) { q += quire_mul(a, T(1)); }
    inline T get() const { return quire_resolve(q); }
    static const char* name() { return "quire"; }
};

// Anton-style wide fixed-point: each exact product (formed in double, exact for
// formats with <= 26 significand bits) is rounded onto a 2^-32 grid and summed in
// a 64-bit integer: associative, deterministic, one extra rounding per term.
template<class T> struct Fix64Acc {
    static constexpr double SCALE = 4294967296.0;   // 2^32
    int64_t q = 0;
    inline void clear() { q = 0; }
    inline void add_prod(const T& a, const T& b) { q += (int64_t)std::nearbyint(double(a) * double(b) * SCALE); }
    inline void sub_prod(const T& a, const T& b) { q -= (int64_t)std::nearbyint(double(a) * double(b) * SCALE); }
    inline void add(const T& a) { q += (int64_t)std::nearbyint(double(a) * SCALE); }
    inline T get() const { return T(double(q) / SCALE); }
    static const char* name() { return "fix64"; }
};

} // namespace fmt

// X-macro list of compute formats: (tag, type)
#define FMT_LIST(X) \
    X(f64, double) X(f32, float) X(bf16, fmt::bf16_t) X(fp16, fmt::fp16_t) \
    X(p32e2, fmt::p32e2_t) X(p16e2, fmt::p16e2_t) X(p16e1, fmt::p16e1_t) \
    X(p8e2, fmt::p8e2_t) X(p8e1, fmt::p8e1_t) X(p8e0, fmt::p8e0_t)
