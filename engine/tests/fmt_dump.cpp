// Dump random operands and Universal results so an independent library can check them.
// Output per type: <tag>.f64 = [N, 7] rows (a, b, a+b, a-b, a*b, a/b, sqrt|a|)
//                  <tag>_quire.f64 = [K, 2*LEN+1] rows (x[0..LEN), y[0..LEN), quire dot)
#include "../formats.hpp"
#include <cstdio>
#include <random>
#include <string>
using namespace fmt;
template<class T, int NB> void dump(const char* tag, std::mt19937_64& g, int N, int K, int LEN, double scale_lo, double scale_hi) {
    auto rnd = [&]() { T x; for (;;) { x.setbits(g() & ((NB == 64) ? ~0ull : ((1ull << NB) - 1))); double d = double(x);
        if (std::isfinite(d) && d != 0 && std::fabs(d) >= scale_lo && std::fabs(d) <= scale_hi) return x; } };
    FILE* f = fopen((std::string(tag) + ".f64").c_str(), "wb");
    for (int i = 0; i < N; ++i) {
        T a = rnd(), b = rnd();
        double r[7] = {double(a), double(b), double(a + b), double(a - b), double(a * b), double(a / b), double(f_sqrt(T(a < T(0) ? -a : a)))};
        fwrite(r, 8, 7, f);
    }
    fclose(f);
    f = fopen((std::string(tag) + "_quire.f64").c_str(), "wb");
    for (int k = 0; k < K; ++k) {
        std::vector<T> x(LEN), y(LEN); QuireAcc<T> q; q.clear();
        for (int i = 0; i < LEN; ++i) { x[i] = rnd(); y[i] = rnd(); q.add_prod(x[i], y[i]); }
        for (auto& v : x) { double d = double(v); fwrite(&d, 8, 1, f); }
        for (auto& v : y) { double d = double(v); fwrite(&d, 8, 1, f); }
        double r = double(q.get()); fwrite(&r, 8, 1, f);
    }
    fclose(f);
}
int main() {
    std::mt19937_64 g(12345);
    const int N = 200000, K = 2000, LEN = 32;
    // operand magnitude windows avoid overflow of sums in the quire's capacity tests trivially; full range for scalar ops
    dump<fp16_t, 16>("fp16", g, N, K, LEN, 0, 1e300);
    dump<bf16_t, 16>("bf16", g, N, K, LEN, 1e-15, 1e15);
    dump<p16e2_t, 16>("p16e2", g, N, K, LEN, 0, 1e300);
    dump<p16e1_t, 16>("p16e1", g, N, K, LEN, 0, 1e300);
    dump<p8e2_t, 8>("p8e2", g, N, K, LEN, 0, 1e300);
    dump<p8e0_t, 8>("p8e0", g, N, K, LEN, 0, 1e300);
    dump<p32e2_t, 32>("p32e2", g, N, K, LEN, 0, 1e300);
    return 0;
}
