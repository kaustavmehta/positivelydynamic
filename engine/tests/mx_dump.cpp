// Dump Universal MX quantization of random float blocks for cross-checking against microsoft/microxcaling.
#include <universal/number/mxfloat/mxfloat.hpp>
#include <cstdio>
#include <random>
using namespace sw::universal;
int main() {
    std::mt19937_64 g(7); std::normal_distribution<float> nd(0.f, 1.f); std::uniform_real_distribution<float> ue(-12.f, 12.f);
    FILE* f = fopen("mx_cases.f32", "wb");
    for (int b = 0; b < 4000; ++b) {
        float x[32]; float sc = std::exp2(ue(g)); for (auto& v : x) v = nd(g) * sc;
        mxint8 qi; qi.quantize(x, 32); mxfp8 qf; qf.quantize(x, 32);
        float yi[32], yf[32]; qi.dequantize(yi, 32); qf.dequantize(yf, 32);
        fwrite(x, 4, 32, f); fwrite(yi, 4, 32, f); fwrite(yf, 4, 32, f);
    }
    fclose(f);
}
