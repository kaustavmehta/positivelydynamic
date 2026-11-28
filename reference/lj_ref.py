"""LOCKED REFERENCE: float64 Lennard-Jones (shifted-force) NVE, velocity Verlet.

Independent pure-numpy implementation (all pairs, minimum image). It is used to
(1) generate equilibrated initial states, (2) produce float64 reference
trajectories, and (3) provide the float64 energy/force functions that the
metric scripts use to evaluate EVERY trajectory, whatever format produced it.
Do not modify to improve results; see MANIFEST.sha256.
Reduced units: sigma = epsilon = m = k_B = 1.
"""
import numpy as np

RC = 2.5
RHO = 0.8442
N_CELLS = 4            # 4x4x4 fcc cells -> 256 atoms
T_TARGET = 0.722
DT = 0.005

# shifted-force LJ: V_sf(r) = V(r) - V(rc) - (r - rc) V'(rc)
def _v(r):
    return 4.0 * (r ** -12 - r ** -6)

def _dv(r):
    return 4.0 * (-12.0 * r ** -13 + 6.0 * r ** -7)

V_RC = _v(RC)
DV_RC = _dv(RC)


def box_length(n_atoms=4 * N_CELLS ** 3, rho=RHO):
    return (n_atoms / rho) ** (1.0 / 3.0)


def fcc_lattice(n_cells=N_CELLS, rho=RHO):
    L = box_length(4 * n_cells ** 3, rho)
    a = L / n_cells
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])
    g = np.array([[i, j, k] for i in range(n_cells) for j in range(n_cells) for k in range(n_cells)], float)
    pos = (g[:, None, :] + basis[None, :, :]).reshape(-1, 3) * a + 0.25 * a
    return pos, L


def pair_terms(pos, L):
    """Return (dx [N,N,3], r [N,N], mask) for i<j pairs within RC, minimum image."""
    d = pos[:, None, :] - pos[None, :, :]
    d -= L * np.rint(d / L)
    r2 = np.einsum('ijk,ijk->ij', d, d)
    n = len(pos)
    iu = np.triu(np.ones((n, n), bool), 1)
    mask = iu & (r2 < RC * RC)
    return d, r2, mask


def potential_energy(pos, L):
    d, r2, mask = pair_terms(pos, L)
    r = np.sqrt(r2[mask])
    return float(np.sum(_v(r) - V_RC - (r - RC) * DV_RC))


def forces(pos, L):
    d, r2, mask = pair_terms(pos, L)
    r = np.sqrt(np.where(mask, r2, 1.0))
    fmag = np.where(mask, -_dv(r) + DV_RC, 0.0)       # along +r_hat (i - j)
    fs = fmag / r
    fij = fs[:, :, None] * d                            # force on i from j (i<j only)
    return fij.sum(axis=1) - fij.sum(axis=0)


def kinetic_energy(vel, m=1.0):
    return 0.5 * m * float(np.sum(vel * vel))


def total_energy(pos, vel, L):
    return potential_energy(pos, L) + kinetic_energy(vel)


def temperature(vel):
    n = len(vel)
    return float(np.sum(vel * vel)) / (3 * n - 3)


def init_velocities(n, T, seed):
    rng = np.random.default_rng(seed)
    v = rng.standard_normal((n, 3))
    v -= v.mean(axis=0)
    v *= np.sqrt(T / temperature(v))
    return v


def velocity_verlet(pos, vel, L, n_steps, dt=DT, f=None, out_every=0, rescale_T=None):
    """Plain float64 velocity Verlet. pos is UNWRAPPED (minimum image handles PBC).
    Returns final (pos, vel, f) and optional frames list of (pos, vel)."""
    pos = pos.copy(); vel = vel.copy()
    if f is None:
        f = forces(pos, L)
    frames = []
    for step in range(1, n_steps + 1):
        vel += 0.5 * dt * f
        pos += dt * vel
        f = forces(pos, L)
        vel += 0.5 * dt * f
        if rescale_T is not None and step % 10 == 0:
            vel *= np.sqrt(rescale_T / temperature(vel))
        if out_every and step % out_every == 0:
            frames.append((pos.copy(), vel.copy()))
    return pos, vel, f, frames


def equilibrated_state(seed, n_equil=4000, n_relax=2000):
    """fcc lattice -> melt with velocity rescaling at T_TARGET -> free NVE relax."""
    pos, L = fcc_lattice()
    vel = init_velocities(len(pos), T_TARGET, seed)
    pos, vel, f, _ = velocity_verlet(pos, vel, L, n_equil, rescale_T=T_TARGET)
    pos, vel, f, _ = velocity_verlet(pos, vel, L, n_relax)
    vel -= vel.mean(axis=0)
    return pos, vel, L
