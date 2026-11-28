"""Cross-check Universal mxint8 / mxfp8(E4M3) block quantization against microsoft/microxcaling."""
import sys, os, numpy as np, torch
sys.path.insert(0, sys.argv[1])          # path to the microxcaling checkout
from mx.mx_ops import quantize_mx_op
from mx.specs import finalize_mx_specs
raw = np.fromfile('mx_cases.f32', dtype=np.float32).reshape(-1, 3, 32)
x = torch.tensor(raw[:, 0]); bad = 0
for elem, k in [('int8', 1), ('fp8_e4m3', 2)]:
    specs = finalize_mx_specs({'w_elem_format': elem, 'a_elem_format': elem, 'scale_bits': 8, 'block_size': 32, 'round': 'nearest', 'custom_cuda': False})
    y = quantize_mx_op(x, specs, elem_format=elem, axes=[-1], round='nearest').numpy()
    mism = int(np.sum(y != raw[:, k]))
    print(f'{elem}: {raw.shape[0]} blocks x 32, mismatches vs microxcaling: {mism}')
    if mism:
        i = np.argwhere(y != raw[:, k])[:3]
        for a, b in i: print('   x', raw[a, 0, b], 'microx', y[a, b], 'universal', raw[a, k, b])
    bad += mism
sys.exit(1 if bad else 0)
