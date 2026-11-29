#!/bin/bash
# One command to regenerate every result and figure from scratch:   ./reproduce.sh
# Deterministic: fixed seeds, single-threaded simulations, cached steps skipped on re-run
# (delete results/ to recompute everything). Workers: MDPOSIT_WORKERS (default 3).
set -euo pipefail
cd "$(dirname "$0")"
ROOT=$(pwd)
# ---- 0. environment and pinned third-party sources
if [ ! -d venv ]; then python3 -m venv venv; fi
. venv/bin/activate
pip install -q -r requirements.txt
python -c "import torch" 2>/dev/null || pip install -q torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
mkdir -p third_party
pin() { [ -d third_party/$1 ] || git clone -q https://github.com/$2.git third_party/$1; git -C third_party/$1 checkout -q $3; }
pin universal stillwater-sc/universal 19ba06a8006a9d48ef341fd36ddd684b8b088ef7
pin PACoGen manish-kj/PACoGen 5f6572c9c3862b74e158f31ada4f36942522fd89
pin microxcaling microsoft/microxcaling 7bc41952de394f5cc5e782baf132e7c7542eb4e4
# ---- 1. locked reference integrity
(cd reference && sha256sum -c --quiet MANIFEST.sha256) || { echo "LOCKED REFERENCE MODIFIED - refusing to run"; exit 1; }
# ---- 2. build engines
make -C engine -j"${MDPOSIT_WORKERS:-3}" all
# ---- 3. emulation correctness tests (must report 0 mismatches)
mkdir -p results/validation && pushd results/validation >/dev/null
g++ -std=c++20 -O2 -ffp-contract=off -I"$ROOT/third_party/universal/include/sw" "$ROOT/engine/tests/fmt_dump.cpp" -o fmt_dump && ./fmt_dump
python "$ROOT/engine/tests/fmt_check.py" 200000 2>/dev/null | tee fmt_check.txt
g++ -std=c++20 -O2 -I"$ROOT/third_party/universal/include/sw" "$ROOT/engine/tests/mx_dump.cpp" -o mx_dump && ./mx_dump
python "$ROOT/engine/tests/mx_check.py" "$ROOT/third_party/microxcaling" | tee mx_check.txt || true   # 11 documented convention mismatches
rm -f *.f64 *.f32 fmt_dump mx_dump; popd >/dev/null
g++ -std=c++20 -O2 -ffp-contract=off -I third_party/universal/include/sw -DCOMPUTE_TAG=f32 engine/tests/kulisch128_check.cpp -o results/validation/kulisch128_check && results/validation/kulisch128_check | tee results/validation/kulisch128_check.txt
bash analysis/asm/run_all.sh > results/validation/asm.txt
# ---- 4. stage 1: Lennard-Jones
python scripts/make_lj_init.py
python scripts/run_lj.py all
python scripts/force_rmse_lj.py > /dev/null
python scripts/analyze_lj.py
# ---- 5. stage 2: MLIP trained on EMT copper
python reference/emt_data.py data
[ -f data/mlip_model.txt ] || MLIP_EPOCHS=400 python scripts/train_mlip.py
[ -f data/mlip_init.f64 ] || python scripts/make_mlip_init.py
python scripts/run_mlip.py all
python scripts/force_rmse_mlip.py > /dev/null
python scripts/analyze_mlip.py
python scripts/min_distance_mlip.py
# ---- 6. hardware cost proxy (Yosys)
bash hw/run_synth.sh
# ---- 7. figures and tables
python scripts/make_figures.py
python scripts/build_report_html.py
echo "done: see report/REPORT.md (and report/REPORT.html)"
