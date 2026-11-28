// every posit<16,2> and posit<8,2> bit pattern: value as double (for SoftPosit comparison) and double->posit round trip
#include "../../engine/formats.hpp"
#include <cstdio>
int main() {
    FILE* f = fopen("p16e2_all.f64", "wb"); long bad = 0;
    for (unsigned b = 0; b < 65536; ++b) { fmt::p16e2_t p; p.setbits(b); double d = double(p); fwrite(&d, 8, 1, f);
        if (!p.isnar()) { fmt::p16e2_t q(d); if (!(q == p)) bad++; } }
    fclose(f);
    f = fopen("p8e2_all.f64", "wb");
    for (unsigned b = 0; b < 256; ++b) { fmt::p8e2_t p; p.setbits(b); double d = double(p); fwrite(&d, 8, 1, f);
        if (!p.isnar()) { fmt::p8e2_t q(d); if (!(q == p)) bad++; } }
    fclose(f);
    printf("round-trip failures: %ld\n", bad);
}
