#!/bin/bash
# Rebuild and re-run the whole compiler/assembly investigation.
set -e; cd "$(dirname "$0")"
U=../../third_party/universal/include/sw; FL="-std=c++20 -O2 -ffp-contract=off -fno-fast-math -I$U"
g++ $FL -no-pie -rdynamic kernels.cpp main_ref.cpp -o kernels.exe
objdump -d --no-show-raw-insn -C kernels.exe > kernels_linked.s
python3 callgraph.py kernels_linked.s
g++ $FL p16_exhaustive.cpp -o p16_exhaustive && ./p16_exhaustive && python3 p_exhaustive_check.py
mkdir -p optbin
declare -A V=( [A_O2_nocontract]="-O2 -ffp-contract=off -fno-fast-math" [B_O0]="-O0 -ffp-contract=off" [C_O3_native_nocontract]="-O3 -march=native -ffp-contract=off" [D_O3_native_default]="-O3 -march=native" [E_O3_native_fastmath]="-O3 -march=native -ffast-math" )
for v in "${!V[@]}"; do for t in f32 p16e2 fp16; do g++ -std=c++20 ${V[$v]} -I$U -DCOMPUTE_TAG=$t ../../engine/lj.cpp -o optbin/lj_${t}_$v & done; done; wait
./opt_sensitivity.sh | tee opt_sensitivity.txt
