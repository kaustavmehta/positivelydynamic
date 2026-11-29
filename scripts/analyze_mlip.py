"""Score every MLIP run with the locked float64 metrics -> results/mlip/metrics.csv (+ series npz).
Energy = float64 MLIP potential (locked numpy reference) + kinetic energy, in eV."""
import os, sys, json, glob, csv
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'reference'))
import mlp_ref as R, metrics as M
from multiprocessing import Pool
from ase import units

RUNS = os.path.join(ROOT, 'results', 'mlip', 'runs')
SER = os.path.join(ROOT, 'results', 'mlip', 'series'); os.makedirs(SER, exist_ok=True)
MODEL = R.load_model(os.path.join(ROOT, 'data', 'mlip_model.txt'))
PS = 1000 * units.fs    # ASE time units per picosecond
FUSE_R = 1.5            # A. Training data never goes below 1.91 A, and the float64 MLIP has an unphysical hole below about 1.7 A
                        # (no repulsive core): a pair closer than 1.5 A means the trajectory has fallen into it ("atom fusion").

def min_pair_distance(frames, box):
    n = frames.shape[2]; iu = np.triu_indices(n, 1); out = np.full(len(frames), np.nan)
    for k, f in enumerate(frames):
        p = f[0]
        if not np.all(np.isfinite(p)): break
        d = p[:, None, :] - p[None, :, :]; d -= box * np.rint(d / box)
        out[k] = np.sqrt(np.einsum('ijk,ijk->ij', d, d))[iu].min()
    return out

def energy_fn(p, v, box):
    return R.total_energy(MODEL, p, v, box)

def label(meta):
    nm = meta['numerics']
    if nm['mode'] == 'quant':
        return dict(mode='quant', compute='f32', acc='native', nn=nm['nn'], nnacc=nm['nnacc'])
    return dict(mode='full', compute=nm['compute'], acc=nm['acc'], nn='', nnacc='')

def analyze(d):
    name = os.path.basename(d)
    meta, fr = M.load_run(d)
    n, box, dt = meta['n_atoms'], meta['box'], meta['dt']
    row = dict(name=name, pos=meta['pos'], steps=meta['steps'], reverse=meta['reverse'], unstable_step=meta['unstable_step'], **label(meta))
    if meta['reverse']:
        row['rev_pos_rms'] = M.rms_distance(fr[0, 0], fr[-1, 0]); row['rev_vel_rms'] = M.rms_distance(fr[0, 1], fr[-1, 1])
        row['rev_bitwise'] = bool(np.array_equal(fr[0], fr[-1]))
        return row
    t = np.arange(len(fr)) * meta['out_every'] * dt / PS        # picoseconds
    E = M.energy_series(fr, box, energy_fn)
    row['E0_per_atom'] = E[0] / n
    row['t_instab_energy'] = M.first_instability(t, E, n)
    if meta['unstable_step'] >= 0 and row['t_instab_energy'] is None:
        row['t_instab_energy'] = meta['unstable_step'] * dt / PS
    rmin = min_pair_distance(fr, box)
    fused = np.where(rmin < FUSE_R)[0]
    row['t_fuse'] = float(t[fused[0]]) if len(fused) else None
    row['min_pair_A'] = float(np.nanmin(rmin))
    cands = [x for x in (row['t_instab_energy'], row['t_fuse']) if x is not None]
    row['t_instab'] = min(cands) if cands else None
    ok = np.isfinite(E)
    if row['t_instab'] is not None: ok &= t < row['t_instab']
    row['drift'], row['fluct'] = M.drift_and_fluct(t[ok], E[ok], n)      # eV/atom/ps, eV/atom
    row['abs_dE_end'] = float(abs(E[ok][-1] - E[0]) / n) if ok.sum() else np.nan
    good = fr[ok]
    if row['t_instab'] is None and len(good) > 50:
        r, g = M.rdf(good, box, n_bins=120, every=5)
        tl, m = M.msd(good, meta['out_every'] * dt / PS, max_lag=len(good) // 3)
        row['D'] = M.diffusion_coefficient(tl, m)                        # A^2/ps
        np.savez(os.path.join(SER, name + '.npz'), t=t, E=E, r=r, g=g, tl=tl, msd=m)
    else:
        np.savez(os.path.join(SER, name + '.npz'), t=t, E=E)
    return row

if __name__ == '__main__':
    dirs = sorted(d for d in glob.glob(os.path.join(RUNS, '*')) if os.path.exists(os.path.join(d, 'meta.json')))
    with Pool(int(os.environ.get('MDPOSIT_WORKERS', '3'))) as p:
        rows = p.map(analyze, dirs)
    refs = [r for r in rows if r['name'].startswith('grid__f64__f64__native__n5000')]
    gref = [np.load(os.path.join(SER, r['name'] + '.npz'))['g'] for r in refs]
    g0 = np.mean(gref, 0); Dref = np.array([r['D'] for r in refs])
    for r in rows:
        f = os.path.join(SER, r['name'] + '.npz')
        if os.path.exists(f) and 'g' in np.load(f):
            r['rdf_rmsdev'] = float(np.sqrt(np.mean((np.load(f)['g'] - g0) ** 2)))
            r['D_reldev'] = float((r['D'] - Dref.mean()) / Dref.mean())
    summ = dict(n_ref=len(refs), D_ref_mean=float(Dref.mean()), D_ref_std=float(Dref.std(ddof=1)),
                rdf_ref_rmsdev=[float(np.sqrt(np.mean((g - g0) ** 2))) for g in gref])
    json.dump(summ, open(os.path.join(ROOT, 'results', 'mlip', 'reference_spread.json'), 'w'), indent=1)
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k != 'name', k))
    with open(os.path.join(ROOT, 'results', 'mlip', 'metrics.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys); w.writeheader(); [w.writerow(r) for r in rows]
    print(len(rows), 'runs analysed;', summ)
