"""LOCKED REFERENCE: ground-truth data from ASE's built-in EMT copper potential (float64,
no downloads). Generates labelled configurations (energy, forces) for MLIP training and a
held-out liquid starting configuration for NVE runs. Deterministic (fixed seeds)."""
import os, sys, json
import numpy as np
from ase.build import bulk
from ase.calculators.emt import EMT
from ase.md.langevin import Langevin
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
from ase import units

A0 = 3.59            # EMT Cu equilibrium lattice constant (0.005 A grid scan)
REP = 3              # 3x3x3 conventional cells = 108 atoms
DT = 2.0 * units.fs

def _sample(scale, T_list, n_samples, every, seed, melt_T=None):
    at = bulk('Cu', 'fcc', a=A0 * scale, cubic=True).repeat(REP)
    at.calc = EMT()
    rng = np.random.default_rng(seed)
    out = []
    MaxwellBoltzmannDistribution(at, temperature_K=melt_T or T_list[0], rng=rng)
    if melt_T:
        Langevin(at, DT, temperature_K=melt_T, friction=0.02, rng=rng, fixcm=False).run(1000)
    for T in T_list:
        dyn = Langevin(at, DT, temperature_K=T, friction=0.02, rng=rng, fixcm=False)
        dyn.run(500)
        for _ in range(n_samples):
            dyn.run(every)
            out.append((at.get_positions().copy(), at.cell.lengths()[0], at.get_potential_energy(), at.get_forces().copy(), scale, T))
    return out

def generate(path):
    data = []
    seed = 100
    for scale in [1.04, 1.05, 1.06]:                       # liquid
        data += _sample(scale, [1400, 1700, 2000], 60, 20, seed, melt_T=2500); seed += 1
    data += _sample(1.02, [2500], 60, 20, seed, melt_T=2500); seed += 1   # hot, compressed
    for scale in [0.99, 1.00, 1.01, 1.02, 1.03]:           # solid
        data += _sample(scale, [300, 700, 1100], 40, 20, seed); seed += 1
    pos = np.array([d[0] for d in data]); box = np.array([d[1] for d in data])
    E = np.array([d[2] for d in data]); F = np.array([d[3] for d in data])
    meta = np.array([[d[4], d[5]] for d in data])
    np.savez(path, pos=pos, box=box, energy=E, forces=F, scale_T=meta)
    return len(data)

def liquid_start(path, seed=7, scale=1.05, T=1700):
    """Held-out liquid configuration (separate seed) for NVE runs: positions, velocities (A, A/ase-time), box."""
    at = bulk('Cu', 'fcc', a=A0 * scale, cubic=True).repeat(REP)
    at.calc = EMT()
    rng = np.random.default_rng(seed)
    MaxwellBoltzmannDistribution(at, temperature_K=2500, rng=rng)
    Langevin(at, DT, temperature_K=2500, friction=0.02, rng=rng, fixcm=False).run(1000)
    Langevin(at, DT, temperature_K=T, friction=0.02, rng=rng, fixcm=False).run(1500)
    np.savez(path, pos=at.get_positions(), vel=at.get_velocities(), box=at.cell.lengths()[0],
             masses=at.get_masses())

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(os.path.join(out, 'emt_train.npz')):
        print('configs', generate(os.path.join(out, 'emt_train.npz')))
    if not os.path.exists(os.path.join(out, 'emt_liquid_start.npz')):
        liquid_start(os.path.join(out, 'emt_liquid_start.npz'))
