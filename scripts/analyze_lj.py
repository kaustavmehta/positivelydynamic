"""Score every LJ run with the locked float64 metrics -> results/lj/metrics.csv (+ series npz)."""
import os, sys, json, glob, csv
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'reference'))
import lj_ref as R, metrics as M
from multiprocessing import Pool

RUNS = os.path.join(ROOT, 'results', 'lj', 'runs')
SER = os.path.join(ROOT, 'results', 'lj', 'series'); os.makedirs(SER, exist_ok=True)

def energy_fn(p, v, box):
    return R.total_energy(p, v, box)

def analyze(d):
    name = os.path.basename(d)
    cache = os.path.join(SER, name + '.npz')
    meta, fr = M.load_run(d)
    n, box, dt = meta['n_atoms'], meta['box'], meta['dt']
    row = dict(name=name, pos=meta['pos'], compute=meta['compute'], acc=meta['acc'], steps=meta['steps'],
               reverse=meta['reverse'], unstable_step=meta['unstable_step'])
    if meta['reverse']:
        row['rev_pos_rms'] = M.rms_distance(fr[0, 0], fr[-1, 0])
        row['rev_vel_rms'] = M.rms_distance(fr[0, 1], fr[-1, 1])
        row['rev_bitwise'] = bool(np.array_equal(fr[0], fr[-1]))
        return row
    t = np.arange(len(fr)) * meta['out_every'] * dt
    E = M.energy_series(fr, box, energy_fn)
    row['E0_per_atom'] = E[0] / n
    row['t_end'] = float(t[np.isfinite(E)][-1]) if np.isfinite(E).any() else 0.0
    row['t_instab'] = M.first_instability(t, E, n)
    if meta['unstable_step'] >= 0 and row['t_instab'] is None:
        row['t_instab'] = meta['unstable_step'] * dt
    ok = np.isfinite(E)
    if row['t_instab'] is not None:
        ok &= t < row['t_instab']
    row['drift'], row['fluct'] = M.drift_and_fluct(t[ok], E[ok], n)
    row['abs_dE_end'] = float(abs(E[ok][-1] - E[0]) / n) if ok.sum() else np.nan
    good = fr[ok]
    if row['t_instab'] is None and len(good) > 50:
        r, g = M.rdf(good, box, n_bins=120, every=5)
        tl, m = M.msd(good, meta['out_every'] * dt, max_lag=len(good) // 3)
        row['D'] = M.diffusion_coefficient(tl, m)
        np.savez(cache, t=t, E=E, r=r, g=g, tl=tl, msd=m)
    else:
        np.savez(cache, t=t, E=E)
    return row

if __name__ == '__main__':
    dirs = sorted(d for d in glob.glob(os.path.join(RUNS, '*')) if os.path.exists(os.path.join(d, 'meta.json')))
    with Pool(int(os.environ.get('MDPOSIT_WORKERS', '3'))) as p:
        rows = p.map(analyze, dirs)
    # observable deviations relative to the float64 reference replicas (same initial state)
    refs = [r for r in rows if r['name'].startswith('grid__f64__f64__native__s1__n10000')]
    gref = [np.load(os.path.join(SER, r['name'] + '.npz'))['g'] for r in refs]
    g0 = np.mean(gref, 0); Dref = np.array([r['D'] for r in refs])
    for r in rows:
        f = os.path.join(SER, r['name'] + '.npz')
        if os.path.exists(f) and 'g' in np.load(f) and '__s1__' in r['name']:   # same initial state as the reference replicas
            r['rdf_rmsdev'] = float(np.sqrt(np.mean((np.load(f)['g'] - g0) ** 2)))
            r['D_reldev'] = float((r['D'] - Dref.mean()) / Dref.mean())
    summ = dict(n_ref=len(refs), D_ref_mean=float(Dref.mean()), D_ref_std=float(Dref.std(ddof=1)),
                rdf_ref_rmsdev=[float(np.sqrt(np.mean((g - g0) ** 2))) for g in gref])
    json.dump(summ, open(os.path.join(ROOT, 'results', 'lj', 'reference_spread.json'), 'w'), indent=1)
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k != 'name', k))
    with open(os.path.join(ROOT, 'results', 'lj', 'metrics.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys); w.writeheader(); [w.writerow(r) for r in rows]
    print(len(rows), 'runs analysed;', summ)
