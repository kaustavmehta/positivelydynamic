"""LOCKED METRICS. Every trajectory, whatever number format produced it, is
scored here with float64 arithmetic against float64 physics. Do not modify
to improve results; see MANIFEST.sha256.

Trajectory file format (written by the engine, read here): a directory with
  meta.json            run metadata (dt, n_atoms, box, out_every, flags ...)
  frames.f64           float64 array [n_frames, 2, n_atoms, 3]: (unwrapped pos, vel)
                       frame 0 = initial state (after conversion to the run's formats)
"""
import json, os
import numpy as np

INSTABILITY_DE_PER_ATOM = 0.05   # |E(t)-E(0)|/N above this (in energy units) => unstable


def load_run(path):
    with open(os.path.join(path, 'meta.json')) as fh:
        meta = json.load(fh)
    raw = np.fromfile(os.path.join(path, 'frames.f64'), dtype='<f8')
    n = meta['n_atoms']
    frames = raw.reshape(-1, 2, n, 3)
    return meta, frames


def energy_series(frames, box, energy_fn):
    """energy_fn(pos, vel, box) -> total energy (float64 physics)."""
    E = np.empty(len(frames))
    for k, fr in enumerate(frames):
        p, v = fr[0], fr[1]
        if not (np.all(np.isfinite(p)) and np.all(np.isfinite(v))):
            E[k:] = np.nan
            break
        E[k] = energy_fn(p, v, box)
    return E


def first_instability(t, E, n_atoms, thresh=INSTABILITY_DE_PER_ATOM):
    dE = np.abs(E - E[0]) / n_atoms
    bad = ~np.isfinite(dE) | (dE > thresh)
    if not bad.any():
        return None
    return float(t[np.argmax(bad)])


def drift_and_fluct(t, E, n_atoms):
    """Least-squares slope of E/N vs t (energy per atom per time unit) and the
    standard deviation of the residual (fluctuation per atom)."""
    ok = np.isfinite(E)
    if ok.sum() < 3:
        return np.nan, np.nan
    tt, ee = t[ok], E[ok] / n_atoms
    A = np.vstack([tt, np.ones_like(tt)]).T
    coef, *_ = np.linalg.lstsq(A, ee, rcond=None)
    resid = ee - A @ coef
    return float(coef[0]), float(np.std(resid))


def rdf(frames, box, r_max=None, n_bins=100, every=1):
    n = frames.shape[2]
    r_max = r_max or box / 2
    edges = np.linspace(0, r_max, n_bins + 1)
    h = np.zeros(n_bins)
    iu = np.triu_indices(n, 1)
    cnt = 0
    for fr in frames[::every]:
        p = fr[0]
        d = p[:, None, :] - p[None, :, :]
        d -= box * np.rint(d / box)
        r = np.sqrt(np.einsum('ijk,ijk->ij', d, d))[iu]
        h += np.histogram(r, edges)[0]
        cnt += 1
    rho = n / box ** 3
    shell = 4.0 / 3.0 * np.pi * (edges[1:] ** 3 - edges[:-1] ** 3)
    g = 2.0 * h / (cnt * n * rho * shell)
    return 0.5 * (edges[1:] + edges[:-1]), g


def msd(frames, dt_frame, max_lag=None):
    """Multiple-time-origin MSD of unwrapped positions with COM motion removed."""
    p = frames[:, 0] - frames[:, 0].mean(axis=1, keepdims=True)
    nf = len(p)
    max_lag = max_lag or nf // 2
    lags = np.arange(max_lag)
    out = np.empty(max_lag)
    for L in lags:
        d = p[L:] - p[:nf - L]
        out[L] = np.mean(np.sum(d * d, axis=-1))
    return lags * dt_frame, out


def diffusion_coefficient(t_lag, m, fit_from_frac=0.2):
    """D from Einstein relation, linear fit of MSD over [fit_from_frac*t_max, t_max]."""
    sel = t_lag >= fit_from_frac * t_lag[-1]
    slope = np.polyfit(t_lag[sel], m[sel], 1)[0]
    return float(slope / 6.0)


def rms_distance(a, b):
    return float(np.sqrt(np.mean(np.sum((a - b) ** 2, axis=-1))))


def force_rel_rmse(F, Fref):
    return float(np.sqrt(np.mean((F - Fref) ** 2)) / np.sqrt(np.mean(Fref ** 2)))
