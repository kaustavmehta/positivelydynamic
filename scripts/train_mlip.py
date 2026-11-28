"""Train the radial BP MLIP on EMT Cu data (float64, deterministic, CPU, 1 thread).
Writes data/mlip_model.txt (consumed by the locked reference and the C++ engine) and
results/mlip/train_report.json."""
import os, sys, json, time
import numpy as np
import torch
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'reference'))
import mlp_ref as R

torch.set_num_threads(1); torch.manual_seed(0); torch.use_deterministic_algorithms(True)
torch.set_default_dtype(torch.float64)
K, H1, H2, RC = 16, 32, 32, 5.2
RS = np.linspace(1.9, 5.1, K); ETA = 1.0 / (2 * (RS[1] - RS[0]) ** 2)
EPOCHS = int(os.environ.get('MLIP_EPOCHS', 300)); BATCH = 16; LR = 3e-3; WE, WF = 10.0, 1.0

def load():
    d = np.load(os.path.join(ROOT, 'data', 'emt_train.npz'))
    n = len(d['energy']); perm = np.random.default_rng(0).permutation(n)
    ntr, nva = int(0.8 * n), int(0.1 * n)
    return d, perm[:ntr], perm[ntr:ntr + nva], perm[ntr + nva:]

def config_pairs(pos, box):
    i, j, dvec, r = R.pairs(pos, box, RC)
    return i, j, dvec

class Net(torch.nn.Module):
    def __init__(self, mu, isig):
        super().__init__()
        self.mu = torch.tensor(mu); self.isig = torch.tensor(isig)
        self.Rs = torch.tensor(RS)
        self.l1 = torch.nn.Linear(K, H1); self.l2 = torch.nn.Linear(H1, H2); self.l3 = torch.nn.Linear(H2, 1)
    def descriptors(self, dvec, i, j, natoms):
        r = torch.sqrt((dvec * dvec).sum(1))
        fc = 0.5 * (torch.cos(np.pi * r / RC) + 1.0)
        g = torch.exp(-ETA * (r[:, None] - self.Rs[None, :]) ** 2) * fc[:, None]
        G = torch.zeros(natoms, K).index_add(0, i, g).index_add(0, j, g)
        return G
    def atomic(self, G):
        x = (G - self.mu) * self.isig
        return self.l3(torch.tanh(self.l2(torch.tanh(self.l1(x))))).squeeze(-1)

def batch_tensors(d, idx, cache):
    I, J, D, owner, nat, E, F = [], [], [], [], 0, [], []
    for c in idx:
        i, j, dvec = cache[c]
        n = d['pos'].shape[1]
        I.append(i + nat); J.append(j + nat); D.append(dvec); owner.append(np.full(n, len(E))); nat += n
        E.append(d['energy'][c]); F.append(d['forces'][c])
    return (torch.tensor(np.concatenate(I)), torch.tensor(np.concatenate(J)), torch.tensor(np.concatenate(D)),
            torch.tensor(np.concatenate(owner)), nat, torch.tensor(np.array(E)), torch.tensor(np.concatenate(F)))

def predict(net, bt, create_graph):
    I, J, D, owner, nat, E, F = bt
    D = D.clone().requires_grad_(True)
    G = net.descriptors(D, I, J, nat)
    Ea = net.atomic(G)
    Ec = torch.zeros(len(E)).index_add(0, owner, Ea)
    gD, = torch.autograd.grad(Ec.sum(), D, create_graph=create_graph)
    Fp = torch.zeros(nat, 3).index_add(0, I, -gD).index_add(0, J, gD)
    return Ec, Fp

def main():
    t0 = time.time()
    d, tr, va, te = load()
    n = d['pos'].shape[1]
    cache = {c: config_pairs(d['pos'][c], d['box'][c]) for c in range(len(d['energy']))}
    # descriptor normalisation from the training set
    Gs = []
    for c in tr[:200]:
        i, j, dvec = cache[c]; r = np.sqrt((dvec ** 2).sum(1))
        g = np.exp(-ETA * (r[:, None] - RS[None, :]) ** 2) * (0.5 * (np.cos(np.pi * r / RC) + 1))[:, None]
        G = np.zeros((n, K)); np.add.at(G, i, g); np.add.at(G, j, g); Gs.append(G)
    Gs = np.concatenate(Gs); mu = Gs.mean(0); isig = 1.0 / Gs.std(0)
    net = Net(mu, isig)
    with torch.no_grad():
        net.l3.bias.fill_(float(np.mean(d['energy'][tr]) / n))
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, EPOCHS, eta_min=LR * 0.01)
    rng = np.random.default_rng(1)
    val_bt = batch_tensors(d, va, cache)
    hist = []
    for ep in range(EPOCHS):
        order = rng.permutation(tr)
        for b in range(0, len(order), BATCH):
            bt = batch_tensors(d, order[b:b + BATCH], cache)
            Ec, Fp = predict(net, bt, True)
            loss = WE * torch.mean(((Ec - bt[5]) / n) ** 2) + WF * torch.mean((Fp - bt[6]) ** 2)
            opt.zero_grad(); loss.backward(); opt.step()
        sched.step()
        if ep % 10 == 0 or ep == EPOCHS - 1:
            Ec, Fp = predict(net, val_bt, False)
            e_rmse = float(torch.sqrt(torch.mean(((Ec - val_bt[5]) / n) ** 2))); f_rmse = float(torch.sqrt(torch.mean((Fp - val_bt[6]) ** 2)))
            hist.append((ep, e_rmse, f_rmse)); print(f'ep {ep:4d}  val E-RMSE {1e3*e_rmse:.3f} meV/atom  F-RMSE {f_rmse:.4f} eV/A  {time.time()-t0:.0f}s', flush=True)
    m = dict(K=K, H1=H1, H2=H2, rc=RC, eta=ETA, Rs=RS, mu=mu, isig=isig,
             W1=net.l1.weight.detach().numpy(), b1=net.l1.bias.detach().numpy(),
             W2=net.l2.weight.detach().numpy(), b2=net.l2.bias.detach().numpy(),
             w3=net.l3.weight.detach().numpy().ravel(), b3=float(net.l3.bias.detach().numpy()[0]), amax=np.zeros(4))
    # calibration of activation ranges (for int8 static scales) on 100 training configurations
    amax = np.zeros(4)
    for c in tr[:100]:
        _, _, acts = R.evaluate(m, d['pos'][c], d['box'][c], want_acts=True)
        amax = np.maximum(amax, [np.abs(acts[k]).max() for k in ['x', 'h1', 'g2', 'g1']])
    m['amax'] = amax
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    R.save_model(os.path.join(ROOT, 'data', 'mlip_model.txt'), m)
    # test-set accuracy of the float64 model vs EMT, using the locked numpy reference
    m2 = R.load_model(os.path.join(ROOT, 'data', 'mlip_model.txt'))
    eE, eF, fF = [], [], []
    for c in te:
        E, F = R.evaluate(m2, d['pos'][c], d['box'][c])
        eE.append((E - d['energy'][c]) / n); eF.append(F - d['forces'][c]); fF.append(d['forces'][c])
    eF = np.concatenate(eF); fF = np.concatenate(fF)
    # cross-check torch vs numpy reference on the test set
    Ec, Fp = predict(net, batch_tensors(d, te, cache), False)
    Fn = np.concatenate([R.evaluate(m2, d['pos'][c], d['box'][c])[1] for c in te])
    rep = dict(epochs=EPOCHS, n_train=len(tr), n_val=len(va), n_test=len(te),
               test_E_rmse_meV_atom=1e3 * float(np.sqrt(np.mean(np.square(eE)))),
               test_F_rmse_eV_A=float(np.sqrt(np.mean(eF ** 2))), test_F_rms_eV_A=float(np.sqrt(np.mean(fF ** 2))),
               torch_vs_numpy_maxabs_F=float(np.abs(Fp.detach().numpy() - Fn).max()), amax=list(amax), history=hist,
               train_seconds=time.time() - t0)
    os.makedirs(os.path.join(ROOT, 'results', 'mlip'), exist_ok=True)
    json.dump(rep, open(os.path.join(ROOT, 'results', 'mlip', 'train_report.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'history'}, indent=1))

if __name__ == '__main__':
    main()
