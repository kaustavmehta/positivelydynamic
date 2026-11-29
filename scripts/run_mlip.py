"""All MLIP (stage 2, EMT-Cu-trained BP network) simulations. Usage: python scripts/run_mlip.py [grid|rev|long|all]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from runner import run_jobs, ROOT
from ase import units

DT = repr(2.0 * units.fs)
RUNS = os.path.join('results', 'mlip', 'runs')
MODEL, INIT = 'data/mlip_model.txt', 'data/mlip_init.f64'
COST = {'f64': 2, 'f32': 2, 'bf16': 70, 'fp16': 70, 'p32e2': 150, 'p16e2': 100, 'p16e1': 100}
NN_SCHEMES = ['f32', 'bf16', 'fp16', 'p16e2', 'int8', 'mxint8', 'mxfp8', 'fp8', 'p8e0', 'p8e1', 'p8e2', 'p8e0s', 'p8e1s', 'p8e2s']

def job(pos, comp=None, acc='native', nn=None, nnacc='exact', steps=5000, every=10, tag='grid', reverse=False, perturb=None):
    if nn:
        name = f'{tag}__{pos}__nn-{nn}__{nnacc}__n{steps}'
        cmd = ['engine/bin/mlip_f32', 'run', '--nn', nn, '--nnacc', nnacc]
        cost = 30
    else:
        name = f'{tag}__{pos}__{comp}__{acc}__n{steps}'
        cmd = [f'engine/bin/mlip_{comp}', 'run', '--acc', acc]
        cost = COST[comp] * (2 if acc == 'quire' else 1)
    if perturb: name += f'__p{perturb[1]}'; cmd += ['--perturb', str(perturb[0]), '--pseed', str(perturb[1])]
    out = os.path.join(RUNS, name)
    cmd += ['--model', MODEL, '--init', INIT, '--pos', pos, '--dt', DT, '--steps', str(steps), '--out_every', str(every), '--out', out]
    if reverse: cmd.append('--reverse')
    return (name, cmd, os.path.join(ROOT, out, 'meta.json'), cost * steps * (2 if reverse else 1))

def grid_jobs():
    J = []
    for comp in ['f64', 'f32', 'bf16', 'fp16', 'p32e2', 'p16e2', 'p16e1']:
        for acc in (['native'] if comp == 'f64' else ['native', 'quire']):
            J.append(job('f64', comp, acc))
    for pos, comp, acc in [('f32', 'f32', 'native'), ('fix64', 'f32', 'native'), ('fix64', 'p16e2', 'native'),
                           ('fix64', 'p16e2', 'quire'), ('fix32', 'p16e2', 'quire'), ('fix64', 'f64', 'native')]:
        J.append(job(pos, comp, acc))
    for nn in NN_SCHEMES:
        for nnacc in (['exact'] if nn == 'int8' else ['exact', 'native']):
            J.append(job('f64', nn=nn, nnacc=nnacc))
    for k in range(1, 5):
        J.append(job('f64', 'f64', 'native', perturb=(1e-7, k)))
    return J

def rep_jobs():
    """replicas (initial positions perturbed by 1e-3 A, decorrelated within ~1 ps) for the H3 schemes"""
    J = []
    for k in range(1, 5):
        J.append(job('f64', 'f64', 'native', perturb=(1e-3, 100 + k)))
        for nn in ['int8', 'mxint8', 'mxfp8', 'fp8', 'p8e1', 'p8e2', 'p8e1s', 'p8e2s', 'fp16', 'bf16']:
            if nn in ('fp16', 'bf16'): J.append(job('f64', nn=nn, nnacc='native', perturb=(1e-3, 100 + k)))
            else: J.append(job('f64', nn=nn, nnacc='exact', perturb=(1e-3, 100 + k)))
    return J

def rep_full_jobs():
    """short (5 ps) replicas of the whole-pipeline 16-bit runs, for energy-diffusion statistics (H2 on the MLIP)"""
    return [job('f64', c, a, steps=2500, tag='repfull', perturb=(1e-3, 200 + k))
            for k in (1, 2, 3) for c in ('p16e2', 'p16e1', 'fp16') for a in ('native', 'quire')]

def probe_jobs(n=60):
    """fusion-rate probe: many cheap 10 ps runs from perturbed starts (1e-3 A), float64 vs int8 vs MXINT8 networks"""
    J = []
    for k in range(n):
        J.append(job('f64', 'f64', 'native', tag='probe', perturb=(1e-3, 300 + k)))
        J.append(job('f64', nn='int8', nnacc='exact', tag='probe', perturb=(1e-3, 300 + k)))
        J.append(job('f64', nn='mxint8', nnacc='exact', tag='probe', perturb=(1e-3, 300 + k)))
    return J

def rev_jobs():
    J = []
    for n in [100, 500]:
        for pos in ['f64', 'fix64']:
            J += [job(pos, 'f64', 'native', steps=n, every=n, tag='rev', reverse=True),
                  job(pos, 'p16e2', 'quire', steps=n, every=n, tag='rev', reverse=True),
                  job(pos, 'p16e2', 'native', steps=n, every=n, tag='rev', reverse=True),
                  job(pos, nn='int8', steps=n, every=n, tag='rev', reverse=True),
                  job(pos, nn='p8e2s', steps=n, every=n, tag='rev', reverse=True)]
    return J

def long_jobs(steps=15000, every=25):
    return [job('f64', 'f64', 'native', steps=steps, every=every, tag='long'),
            job('f32', 'f32', 'native', steps=steps, every=every, tag='long'),
            job('fix64', 'p16e2', 'quire', steps=steps, every=every, tag='long'),
            job('fix64', 'p16e2', 'native', steps=steps, every=every, tag='long'),
            job('f64', nn='int8', steps=steps, every=every, tag='long'),
            job('f64', nn='p8e1s', steps=steps, every=every, tag='long'),
            job('f64', nn='mxint8', steps=steps, every=every, tag='long')]

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    J = []
    if what in ('grid', 'all'): J += grid_jobs()
    if what in ('rep', 'all'): J += rep_jobs()
    if what in ('repfull', 'all'): J += rep_full_jobs()
    if what in ('probe', 'all'): J += probe_jobs()
    if what in ('rev', 'all'): J += rev_jobs()
    if what in ('long', 'all'): J += long_jobs()
    print(len(J), 'jobs'); run_jobs(J)
