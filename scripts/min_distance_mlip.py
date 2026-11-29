"""Minimum interatomic distance over every MLIP trajectory (physical-sanity check that the energy metric cannot see:
the float64 MLIP has no repulsive core below its training range, so fused atoms do not raise its energy).
-> results/mlip/min_distance.csv"""
import os, sys, glob, csv
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'reference'))
import metrics as M
from multiprocessing import Pool
TRAIN_MIN = None

def one(d):
    meta, fr = M.load_run(d); box = meta['box']; n = meta['n_atoms']
    iu = np.triu_indices(n, 1); rmin = np.inf; tfirst = None
    dt = meta['out_every'] * meta['dt'] / (1000 * 0.09822694788464065)   # ASE time units -> ps
    for k, f in enumerate(fr):
        p = f[0]
        if not np.all(np.isfinite(p)): break
        dd = p[:, None, :] - p[None, :, :]; dd -= box * np.rint(dd / box)
        r = np.sqrt(np.einsum('ijk,ijk->ij', dd, dd))[iu].min()
        rmin = min(rmin, r)
        if r < 1.5 and tfirst is None: tfirst = k * dt
    return dict(name=os.path.basename(d), min_pair_distance_A=float(rmin), first_time_below_1p5A_ps=tfirst)

if __name__ == '__main__':
    d = np.load(os.path.join(ROOT, 'data', 'emt_train.npz'))
    tm = np.inf
    for c in range(0, len(d['energy']), 5):
        p = d['pos'][c]; box = d['box'][c]; dd = p[:, None, :] - p[None, :, :]; dd -= box * np.rint(dd / box)
        r = np.sqrt(np.einsum('ijk,ijk->ij', dd, dd)); np.fill_diagonal(r, np.inf); tm = min(tm, r.min())
    dirs = sorted(x for x in glob.glob(os.path.join(ROOT, 'results', 'mlip', 'runs', '*')) if os.path.exists(os.path.join(x, 'meta.json')))
    with Pool(int(os.environ.get('MDPOSIT_WORKERS', '3'))) as pool:
        rows = pool.map(one, dirs)
    with open(os.path.join(ROOT, 'results', 'mlip', 'min_distance.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); [w.writerow(r) for r in rows]
    print(f'training-set minimum pair distance: {tm:.3f} A')
    bad = [r for r in rows if r['min_pair_distance_A'] < 1.5]
    print(f'{len(bad)} of {len(rows)} trajectories have a pair closer than 1.5 A:')
    for r in sorted(bad, key=lambda r: r['min_pair_distance_A']): print(f"  {r['name']:48s} rmin {r['min_pair_distance_A']:.3f} A  first < 1.5 A at {r['first_time_below_1p5A_ps']}")
    ok = sorted(r['min_pair_distance_A'] for r in rows if r['min_pair_distance_A'] >= 1.5)
    print('others: rmin range %.3f - %.3f A' % (ok[0], ok[-1]))
