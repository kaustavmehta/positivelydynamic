// Small kernels compiled with exactly the engine's flags, to inspect what the compiler emits.
#include "../../engine/formats.hpp"
using namespace fmt;
extern "C" {
p16e2_t k_p16_mul(p16e2_t a, p16e2_t b) { return a * b; }
p16e2_t k_p16_add(p16e2_t a, p16e2_t b) { return a + b; }
p16e2_t k_p16_div(p16e2_t a, p16e2_t b) { return a / b; }
p16e2_t k_p16_from_double(double x) { return p16e2_t(x); }
double  k_p16_to_double(p16e2_t a) { return double(a); }
p16e2_t k_p16_sqrt(p16e2_t a) { return f_sqrt(a); }
p8e2_t  k_p8_mul(p8e2_t a, p8e2_t b) { return a * b; }
fp16_t  k_fp16_mul(fp16_t a, fp16_t b) { return a * b; }
float   k_f32_axpy(float a, float x, float y) { return a * x + y; }       // must NOT become an FMA
double  k_f64_axpy(double a, double x, double y) { return a * x + y; }
void    k_quire_mac(quire<p16e2_t>& q, p16e2_t a, p16e2_t b) { q += quire_mul(a, b); }
p16e2_t k_quire_resolve(const quire<p16e2_t>& q) { return quire_resolve(q); }
// the LJ pair kernel scalar part, as in lj.cpp
p16e2_t k_lj_fs(p16e2_t r2, p16e2_t c48, p16e2_t c24, p16e2_t vpc) {
    p16e2_t one(1.0); p16e2_t r2i = one / r2; p16e2_t r6i = r2i * r2i * r2i;
    return r2i * r6i * (c48 * r6i - c24) + vpc * (one / f_sqrt(r2));
}
p16e2_t k_constfold() { p16e2_t a(1.5), b(2.25); return a * b + p16e2_t(0.1); }   // may be folded at compile time
long double k_fix_incr(long long v, long double c) { return std::nearbyintl((long double)v * c); }
}
