// Reference posit arithmetic using the stillwater-sc Universal library.
// Usage: posit_ref <nbits> <es> <op> < in.txt > out.txt
//   op = add | mul | mac | decode
//   input lines: hex operands separated by spaces (add/mul: a b ; mac: a b c -> round(round(a*b)+c) ; decode: a)
//   output lines: hex posit result (decode: C99 hexfloat of the value, or "nar")
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
#include <universal/number/posit/posit.hpp>

using namespace sw::universal;

template<unsigned N, unsigned ES>
int run(const char* op) {
    using P = posit<N, ES>;
    std::string line;
    const unsigned long long mask = (N == 64) ? ~0ull : ((1ull << N) - 1ull);
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        std::istringstream ss(line);
        unsigned long long v[3] = {0, 0, 0};
        int k = 0;
        std::string tok;
        while (k < 3 && (ss >> tok)) v[k++] = std::strtoull(tok.c_str(), nullptr, 16);
        P a, b, c, r;
        a.setbits(v[0]); b.setbits(v[1]); c.setbits(v[2]);
        if (!std::strcmp(op, "add")) r = a + b;
        else if (!std::strcmp(op, "mul")) r = a * b;
        else if (!std::strcmp(op, "mac")) { P t = a * b; r = t + c; }
        else if (!std::strcmp(op, "decode")) {
            if (a.isnar()) std::printf("nar\n");
            else std::printf("%a\n", double(a));
            continue;
        } else { std::fprintf(stderr, "bad op\n"); return 2; }
        std::printf("%llx\n", (unsigned long long)(r.encoding() & mask));
    }
    return 0;
}

int main(int argc, char** argv) {
    if (argc != 4) { std::fprintf(stderr, "usage: posit_ref nbits es op\n"); return 2; }
    int n = std::atoi(argv[1]), es = std::atoi(argv[2]);
    const char* op = argv[3];
    if (n == 8 && es == 0) return run<8, 0>(op);
    if (n == 8 && es == 2) return run<8, 2>(op);
    if (n == 16 && es == 1) return run<16, 1>(op);
    if (n == 16 && es == 2) return run<16, 2>(op);
    if (n == 32 && es == 2) return run<32, 2>(op);
    std::fprintf(stderr, "unsupported config\n");
    return 2;
}
