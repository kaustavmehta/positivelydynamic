"""All Lennard-Jones (stage 1) simulations. Usage: python scripts/run_lj.py [grid|long|rev|force|all]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from runner import run_jobs, ROOT

L = json.load(open(os.path.join(ROOT, 'data', 'lj_box.json')))['box']
RUNS = os.path.join('results', 'lj', 'runs')
# rough relative cost per step (ms), used only for scheduling
COST = {'f64': .2, 'f32': .2, 'bf16': 8, 'fp16': 8, 'p32e2': 20, 'p16e2': 12, 'p16e1': 12, 'p8e2': 10, 'p8e1': 10, 'p8e0': 10}
COMPUTES = ['f64', 'f32', 'bf16', 'fp16', 'p32e2', 'p16e2', 'p16e1', 'p8e2', 'p8e1', 'p8e0']

def job(pos, comp, acc, steps, every, seed=1, tag='grid', reverse=False, perturb=None, store_only=False):
    b = 'ljso_' if store_only else 'lj_'
    name = f'{tag}__{pos}__{comp}{"_so" if store_only else ""}__{acc}__s{seed}__n{steps}' + (f'__p{perturb[1]}' if perturb else '')
    out = os.path.join(RUNS, name)
    cmd = [f'engine/bin/{b}{comp}', 'run', '--init', f'data/lj_init_seed{seed}.f64', '--box', repr(L), '--pos', pos,
           '--acc', acc, '--steps', str(steps), '--out_every', str(every), '--out', out]
    if reverse: cmd.append('--reverse')
    if perturb: cmd += ['--perturb', str(perturb[0]), '--pseed', str(perturb[1])]
    cost = COST[comp] * steps * (2 if reverse else 1) * (1.8 if acc == 'quire' else 1)
    return (name, cmd, os.path.join(ROOT, out, 'meta.json'), cost)

def grid_jobs(steps=10000, every=20):
    J = []
    for comp in COMPUTES:                                  # block A: compute x accumulation (f64 positions)
        for acc in ['native', 'quire', 'fix64']:
            if comp == 'f64' and acc == 'quire': continue   # 4226-bit double quire: pointless for the reference
            J.append(job('f64', comp, acc, steps, every))
    for pos in ['f32', 'fix32', 'fix64']:                  # block B: position format x compute x accumulation
        for comp in ['f64', 'f32', 'bf16', 'fp16', 'p32e2', 'p16e2', 'p16e1']:
            for acc in (['native'] if comp == 'f64' else ['native', 'quire']):
                J.append(job(pos, comp, acc, steps, every))
    for comp in ['fp16', 'bf16', 'p16e2', 'p8e2']:         # load/store-only rounding (the emulation trap)
        J.append(job('f64', comp, 'native', steps, every, store_only=True))
    for k in range(1, 5):                                  # float64 replicas: natural trajectory-to-trajectory spread
        J.append(job('f64', 'f64', 'native', steps, every, perturb=(1e-9, k)))
    return J

def rep_jobs(steps=10000, every=20):
    """independent replicas (equilibrated states from seeds 2-4) for the comparisons behind H1/H2"""
    cfgs = [('f64', 'f64', 'native'), ('f32', 'f32', 'native'), ('f64', 'p16e2', 'native'), ('f64', 'p16e2', 'quire'),
            ('f64', 'p16e1', 'native'), ('f64', 'p16e1', 'quire'), ('f64', 'fp16', 'native'), ('f64', 'fp16', 'quire'),
            ('fix64', 'p16e2', 'quire'), ('fix64', 'p16e1', 'quire')]
    return [job(p, c, a, steps, every, seed=s) for s in (2, 3, 4) for p, c, a in cfgs]

def long_jobs(steps=50000, every=100):
    cfgs = [('f64', 'f64', 'native'), ('f32', 'f32', 'native'), ('f32', 'f32', 'quire'), ('fix32', 'f32', 'native'),
            ('fix64', 'p16e2', 'quire'), ('fix64', 'p16e2', 'native'),
            ('fix64', 'p16e1', 'quire'), ('fix64', 'p16e1', 'native'), ('fix64', 'fp16', 'quire'), ('fix32', 'p16e2', 'quire')]
    return [job(p, c, a, steps, every, tag='long') for p, c, a in cfgs]

def rev_jobs():
    J = []
    for n in [100, 1000]:
        for pos in ['f64', 'f32', 'fix32', 'fix64']:
            J.append(job(pos, 'f64', 'native', n, n, tag='rev', reverse=True))
            for comp in ['f32', 'bf16', 'p16e2']:
                for acc in ['native', 'quire']:
                    J.append(job(pos, comp, acc, n, n, tag='rev', reverse=True))
    for n in [3000, 10000]:      # onset of chaotic amplification with float positions
        for comp, acc in [('f64', 'native'), ('f32', 'native'), ('p16e2', 'quire'), ('bf16', 'native')]:
            J.append(job('f64', comp, acc, n, n, tag='rev', reverse=True))
        J.append(job('fix64', 'p16e2', 'quire', n, n, tag='rev', reverse=True))
    return J

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    J = []
    if what in ('grid', 'all'): J += grid_jobs()
    if what in ('rev', 'all'): J += rev_jobs()
    if what in ('rep', 'all'): J += rep_jobs()
    if what in ('long', 'all'): J += long_jobs()
    print(len(J), 'jobs')
    run_jobs(J)
