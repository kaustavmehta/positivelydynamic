#!/bin/bash
# Does the compiler change the numbers? Same source, 5 flag sets; 300 LJ steps; bitwise comparison vs production (-O2 -ffp-contract=off).
set -e
cd "$(dirname "$0")"
L=6.718384765530028; INIT=../../data/lj_init_seed1.f64; T=$(mktemp -d)
printf "%-6s %-6s %-7s %-26s %6s %-28s %s\n" compute pos acc flags fma_insns all_frames velocities_only
for t in f32 p16e2 fp16; do for pos in f64 fix64; do for acc in native quire; do
  ref=""
  for v in A_O2_nocontract B_O0 C_O3_native_nocontract D_O3_native_default E_O3_native_fastmath; do
    b=optbin/lj_${t}_$v
    $b run --init $INIT --box $L --pos $pos --acc $acc --steps 300 --out_every 100 --out $T/$v >/dev/null
    h=$(sha256sum $T/$v/frames.f64 | cut -c1-16)
    nf=$(objdump -d --no-show-raw-insn $b | grep -cE "\svfn?m(add|sub)[0-9]+[sp][sd]" || true)
    if [ -z "$ref" ]; then ref=$h; refdir=$T/ref_${t}_${pos}_${acc}; cp -r $T/$v $refdir; fi
    [ "$h" == "$ref" ] && r="identical" || r="DIFFERENT"
    vr=$(python3 -c "import numpy as np,sys;a=np.fromfile('$refdir/frames.f64').reshape(-1,2,256,3);b=np.fromfile('$T/$v/frames.f64').reshape(-1,2,256,3);print('identical' if np.array_equal(a[:,1],b[:,1]) else 'DIFFERENT')")
    printf "%-6s %-6s %-7s %-26s %6s %-28s %s\n" $t $pos $acc $v $nf "$r" "$vr"
  done
done; done; done
rm -rf $T
