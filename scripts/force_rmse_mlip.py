"""MLIP force error of every numerics configuration vs the float64 MLIP (locked reference),
on (a) 20 held-out EMT test configurations (also vs EMT ground truth = model error) and
(b) 20 snapshots of the float64 NVE liquid trajectory."""
import os, sys, json, subprocess, csv
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'reference')); sys.path.insert(0, os.path.dirname(__file__))
import mlp_ref as R, metrics as M
from multiprocessing import Pool
from run_mlip import NN_SCHEMES
OUT = os.path.join(ROOT, 'results', 'mlip', 'force'); os.makedirs(OUT, exist_ok=True)
MODEL_F = os.path.join(ROOT, 'data', 'mlip_model.txt')

def prepare():
    m = R.load_model(MODEL_F)
    d = np.load(os.path.join(ROOT, 'data', 'emt_train.npz'))
    te = np.random.default_rng(0).permutation(len(d['energy']))[int(0.9 * len(d['energy'])):][:20]   # test split (as in training)
    a = [np.concatenate([[d['box'][c]], d['pos'][c].ravel()]) for c in te]
    meta, fr = M.load_run(os.path.join(ROOT, 'results', 'mlip', 'runs', 'grid__f64__f64__native__n5000'))
    b = [np.concatenate([[meta['box']], fr[k, 0].ravel()]) for k in np.linspace(25, len(fr) - 1, 20).astype(int)]
    for tag, frames, emt in [('emt_test', a, d['forces'][te]), ('nve_liquid', b, None)]:
        np.array(frames).astype('<f8').tofile(os.path.join(OUT, f'{tag}.f64'))
        ref = np.array([R.evaluate(m, f[1:].reshape(-1, 3), f[0])[1] for f in frames])
        ref.astype('<f8').tofile(os.path.join(OUT, f'{tag}_ref.f64'))
        if emt is not None: emt.astype('<f8').tofile(os.path.join(OUT, f'{tag}_emt.f64'))

def one(cfg):
    tag, pos, comp, acc, nn, nnacc = cfg
    key = f'{tag}__{pos}__' + (f'nn-{nn}__{nnacc}' if nn else f'{comp}__{acc}')
    out = os.path.join(OUT, f'F__{key}.f64')
    if not os.path.exists(out):
        cmd = [os.path.join(ROOT, 'engine', 'bin', 'mlip_' + ('f32' if nn else comp)), 'force', '--model', MODEL_F,
               '--frames', os.path.join(OUT, f'{tag}.f64'), '--n', '108', '--pos', pos, '--out', out]
        cmd += ['--nn', nn, '--nnacc', nnacc] if nn else ['--acc', acc]
        subprocess.run(cmd, check=True)
    F = np.fromfile(out); Fr = np.fromfile(os.path.join(OUT, f'{tag}_ref.f64'))
    row = dict(set=tag, pos=pos, mode='quant' if nn else 'full', compute='f32' if nn else comp, acc=acc if not nn else 'native',
               nn=nn or '', nnacc=nnacc if nn else '', rel_rmse=M.force_rel_rmse(F, Fr),
               rmse_eV_A=float(np.sqrt(np.mean((F - Fr) ** 2))), finite=bool(np.all(np.isfinite(F))))
    emt = os.path.join(OUT, f'{tag}_emt.f64')
    if os.path.exists(emt):
        Fe = np.fromfile(emt); row['rmse_vs_emt_eV_A'] = float(np.sqrt(np.mean((F - Fe) ** 2)))
    return row

if __name__ == '__main__':
    prepare()
    cfgs = []
    for tag in ['emt_test', 'nve_liquid']:
        for comp in ['f64', 'f32', 'bf16', 'fp16', 'p32e2', 'p16e2', 'p16e1']:
            for acc in (['native'] if comp == 'f64' else ['native', 'quire', 'fix64']):
                cfgs.append((tag, 'f64', comp, acc, None, None))
        for nn in NN_SCHEMES:
            for nnacc in (['exact'] if nn == 'int8' else ['exact', 'native']):
                cfgs.append((tag, 'f64', None, None, nn, nnacc))
    with Pool(int(os.environ.get('MDPOSIT_WORKERS', '3'))) as p:
        rows = p.map(one, cfgs)
    keys = sorted({k for r in rows for k in r})
    with open(os.path.join(ROOT, 'results', 'mlip', 'force_rmse.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys); w.writeheader(); [w.writerow(r) for r in rows]
    for r in rows: print(r)
