"""Generate equilibrated LJ initial states with the locked float64 reference."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'reference'))
import numpy as np
import lj_ref as R

out = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(out, exist_ok=True)
for seed in [1, 2, 3, 4, 5]:
    fn = os.path.join(out, f'lj_init_seed{seed}.f64')
    if os.path.exists(fn):
        continue
    pos, vel, L = R.equilibrated_state(seed)
    np.concatenate([pos.ravel(), vel.ravel()]).astype('<f8').tofile(fn)
    print(seed, 'T=%.4f' % R.temperature(vel), 'E/N=%.6f' % (R.total_energy(pos, vel, L) / len(pos)))
with open(os.path.join(out, 'lj_box.json'), 'w') as fh:
    json.dump({'box': R.box_length()}, fh)
