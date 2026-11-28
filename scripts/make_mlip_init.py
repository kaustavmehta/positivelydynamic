"""MLIP NVE starting state: held-out EMT liquid configuration, re-equilibrated on the float64
MLIP surface with the locked numpy reference (velocity rescaling, then free NVE)."""
import os, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'reference'))
import mlp_ref as R
from ase import units
DT = 2.0 * units.fs; T_TARGET = 1700.0; KB = units.kB

def vv(m, p, v, box, n, rescale):
    E, F = R.evaluate(m, p, box)
    for s in range(n):
        v = v + 0.5 * DT * F / R.MASS_CU; p = p + DT * v
        E, F = R.evaluate(m, p, box); v = v + 0.5 * DT * F / R.MASS_CU
        if rescale and s % 10 == 0:
            T = R.MASS_CU * np.sum(v * v) / (3 * len(p) - 3) / KB
            v *= np.sqrt(T_TARGET / T)
    return p, v

if __name__ == '__main__':
    m = R.load_model(os.path.join(ROOT, 'data', 'mlip_model.txt'))
    s = np.load(os.path.join(ROOT, 'data', 'emt_liquid_start.npz'))
    p, v, box = s['pos'], s['vel'], float(s['box'])
    v = v - v.mean(0)
    p, v = vv(m, p, v, box, 1500, True)
    p, v = vv(m, p, v, box, 1000, False)
    v = v - v.mean(0)
    np.concatenate([[box], p.ravel(), v.ravel()]).astype('<f8').tofile(os.path.join(ROOT, 'data', 'mlip_init.f64'))
    T = R.MASS_CU * np.sum(v * v) / (3 * len(p) - 3) / KB
    print('box', box, 'T', T, 'E/N', R.total_energy(m, p, v, box) / len(p))
