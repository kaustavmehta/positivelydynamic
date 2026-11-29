#!/usr/bin/env bash
# Reproducible hardware-cost-proxy flow:
#   copy/rename PACoGen + patch HardFloat copy + generate wrappers
#   -> generate seeded test vectors and exact reference results
#   -> RTL simulation (iverilog) and checking
#   -> Yosys synthesis: generic gates (abc -g ...) and synth_xilinx (LUTs)
#   -> gate-level simulation of the synthesized generic netlist
#   -> results/hw_cost.csv, results/verification.csv, results/hw_cost_detail.csv
#
# Environment knobs (defaults are the values used for the committed results):
#   HW_JOBS=2        parallel jobs
#   HW_NRAND=100000  random vectors per non-exhaustive unit
#   HW_GATE_NV=5000  vectors replayed on each gate-level netlist
set -euo pipefail
cd "$(dirname "$0")"
HWDIR="$(pwd)"
if [ -f /home/user/venv/bin/activate ]; then
    # shellcheck disable=SC1091
    source /home/user/venv/bin/activate
fi
export HW_JOBS="${HW_JOBS:-2}"
export HW_NRAND="${HW_NRAND:-100000}"
export HW_GATE_NV="${HW_GATE_NV:-5000}"
export PYTHONHASHSEED=0
export LC_ALL=C

rm -rf "$HWDIR/build" "$HWDIR/results/synth_logs"
rm -f "$HWDIR/results/"*.csv "$HWDIR/results/"*.txt
mkdir -p "$HWDIR/results/synth_logs" "$HWDIR/build"

# sanity: vendored HardFloat archive is the one we downloaded
( cd vendor && sha256sum -c HardFloat-1.zip.sha256 )

{
    echo "yosys:    $(yosys -V)"
    echo "iverilog: $(iverilog -V 2>/dev/null | head -1)"
    echo "g++:      $(g++ --version | head -1)"
    echo "python:   $(python3 --version)"
    python3 -c "import numpy, ml_dtypes; print('numpy:   ', numpy.__version__); print('ml_dtypes:', ml_dtypes.__version__)"
    echo "PACoGen:  $(git -C ../third_party/PACoGen rev-parse HEAD 2>/dev/null || echo 5f6572c)"
    echo "Universal: $(git -C ../third_party/universal rev-parse HEAD 2>/dev/null || echo unknown)"
    echo "HardFloat: $(cat vendor/HardFloat-1.zip.sha256)"
    echo "settings: HW_NRAND=$HW_NRAND HW_GATE_NV=$HW_GATE_NV"
} > "$HWDIR/results/tool_versions.txt"

python3 gen/flow.py prep
python3 gen/selfcheck.py
python3 gen/flow.py vectors
python3 gen/flow.py sim
python3 gen/flow.py synth
python3 gen/flow.py gatesim
python3 gen/flow.py csv
echo "done: $HWDIR/results/hw_cost.csv"
