"""Force error of each (position format, compute format, accumulation) vs the locked float64
reference forces, on 20 snapshots of an independent float64 reference trajectory."""
import os, sys, json, subprocess, itertools, csv
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'reference'))
import lj_ref as R, metrics as M
from multiprocessing import Pool
OUT = os.path.join(ROOT, 'results', 'lj', 'force'); os.makedirs(OUT, exist_ok=True)
L = json.load(open(os.path.join(ROOT, 'data', 'lj_box.json')))['box']

def snapshots():
    fn = os.path.join(OUT, 'snapshots.f64')
    if not os.path.exists(fn):
        x = np.fromfile(os.path.join(ROOT, 'data', 'lj_init_seed2.f64'))
        p, v = x[:768].reshape(256, 3), x[768:].reshape(256, 3)
        _, _, _, frames = R.velocity_verlet(p, v, L, 2000, out_every=100)
        np.array([f[0] for f in frames]).astype('<f8').tofile(fn)
        np.array([R.forces(f[0], L) for f in frames]).astype('<f8').tofile(os.path.join(OUT, 'ref_forces.f64'))
    return fn

def one(args):
    pos, comp, acc, so = args
    out = os.path.join(OUT, f'F__{pos}__{comp}{"_so" if so else ""}__{acc}.f64')
    if not os.path.exists(out):
        b = ('ljso_' if so else 'lj_') + comp
        subprocess.run([os.path.join(ROOT, 'engine', 'bin', b), 'force', '--frames', os.path.join(OUT, 'snapshots.f64'), '--n', '256',
                        '--box', repr(L), '--pos', pos, '--acc', acc, '--out', out], check=True)
    F = np.fromfile(out); Fr = np.fromfile(os.path.join(OUT, 'ref_forces.f64'))
    return dict(pos=pos, compute=comp + ('_storeonly' if so else ''), acc=acc, rel_rmse=M.force_rel_rmse(F, Fr),
                max_abs=float(np.nanmax(np.abs(F - Fr))), finite=bool(np.all(np.isfinite(F))))

if __name__ == '__main__':
    snapshots()
    comps = ['f64', 'f32', 'bf16', 'fp16', 'p32e2', 'p16e2', 'p16e1', 'p8e2', 'p8e1', 'p8e0']
    jobs = [(p, c, a, False) for p in ['f64', 'f32', 'fix32', 'fix64'] for c in comps for a in ['native', 'quire', 'fix64']
            if not (c == 'f64' and a == 'quire')]
    jobs += [('f64', c, 'native', True) for c in ['fp16', 'bf16', 'p16e2', 'p8e2']]
    with Pool(int(os.environ.get('MDPOSIT_WORKERS', '3'))) as p:
        rows = p.map(one, jobs)
    with open(os.path.join(ROOT, 'results', 'lj', 'force_rmse.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); [w.writerow(r) for r in rows]
    for r in rows:
        if r['pos'] == 'f64': print(r)
