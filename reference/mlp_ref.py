"""LOCKED REFERENCE: float64 numpy evaluation of the radial Behler-Parrinello MLIP
(energy, forces, and per-layer activations for calibration). Model text format:
  K H1 H2 rc eta | Rs[K] mu[K] isig[K] W1[H1*K] b1[H1] W2[H2*H1] b2[H2] w3[H2] b3 | amax_x amax_h1 amax_g2 amax_g1
Energy E = sum_i NN(x_i), x_i = (G_i - mu) * isig,
G_ik = sum_{j: r_ij < rc} exp(-eta (r_ij - Rs_k)^2) * 0.5 (cos(pi r_ij / rc) + 1).
Do not modify to improve results; see MANIFEST.sha256."""
import numpy as np


def load_model(path):
    v = np.array(open(path).read().split(), dtype=np.float64)
    K, H1, H2 = int(v[0]), int(v[1]), int(v[2]); rc, eta = v[3], v[4]
    o = 5
    def take(n):
        nonlocal o
        a = v[o:o + n]; o += n; return a
    m = dict(K=K, H1=H1, H2=H2, rc=rc, eta=eta)
    m['Rs'] = take(K); m['mu'] = take(K); m['isig'] = take(K)
    m['W1'] = take(H1 * K).reshape(H1, K); m['b1'] = take(H1)
    m['W2'] = take(H2 * H1).reshape(H2, H1); m['b2'] = take(H2)
    m['w3'] = take(H2); m['b3'] = take(1)[0]
    m['amax'] = take(4)
    return m


def save_model(path, m):
    vals = [m['K'], m['H1'], m['H2'], m['rc'], m['eta']]
    with open(path, 'w') as fh:
        fh.write('%d %d %d %.17g %.17g\n' % tuple(vals))
        for key in ['Rs', 'mu', 'isig', 'W1', 'b1', 'W2', 'b2', 'w3']:
            fh.write(' '.join('%.17g' % x for x in np.ravel(m[key])) + '\n')
        fh.write('%.17g\n' % m['b3'])
        fh.write(' '.join('%.17g' % x for x in m['amax']) + '\n')


def pairs(pos, box, rc):
    n = len(pos)
    i, j = np.triu_indices(n, 1)
    d = pos[i] - pos[j]
    d -= box * np.rint(d / box)
    r = np.sqrt(np.sum(d * d, axis=1))
    sel = r < rc
    return i[sel], j[sel], d[sel], r[sel]


def evaluate(m, pos, box, want_acts=False):
    """Return (E, F[n,3]) in float64; optionally the per-atom matvec inputs for calibration."""
    n = len(pos); K = m['K']
    i, j, d, r = pairs(pos, box, m['rc'])
    arg = np.pi * r / m['rc']
    fc = 0.5 * (np.cos(arg) + 1.0)
    dfc = -0.5 * np.pi / m['rc'] * np.sin(arg)
    t = r[:, None] - m['Rs'][None, :]
    e = np.exp(-m['eta'] * t * t)
    g = e * fc[:, None]
    dg = e * (dfc[:, None] - 2.0 * m['eta'] * t * fc[:, None])
    G = np.zeros((n, K))
    np.add.at(G, i, g); np.add.at(G, j, g)
    x = (G - m['mu']) * m['isig']
    h1 = np.tanh(x @ m['W1'].T + m['b1'])
    h2 = np.tanh(h1 @ m['W2'].T + m['b2'])
    E = float(np.sum(h2 @ m['w3'] + m['b3']))
    g2 = m['w3'][None, :] * (1.0 - h2 * h2)
    g1 = (g2 @ m['W2']) * (1.0 - h1 * h1)
    gx = g1 @ m['W1']
    dEdG = gx * m['isig']
    s = np.sum((dEdG[i] + dEdG[j]) * dg, axis=1)
    c = (s / r)[:, None] * d
    F = np.zeros((n, 3))
    np.add.at(F, i, -c); np.add.at(F, j, c)
    if want_acts:
        return E, F, dict(x=x, h1=h1, g2=g2, g1=g1)
    return E, F


def potential_energy(m, pos, box):
    return evaluate(m, pos, box)[0]


MASS_CU = 63.546

def total_energy(m, pos, vel, box):
    return potential_energy(m, pos, box) + 0.5 * MASS_CU * float(np.sum(vel * vel))
