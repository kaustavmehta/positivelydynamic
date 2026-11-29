"""All figures and summary tables for the report, from results/*/metrics.csv etc.
python scripts/make_figures.py  ->  report/figures/*.png, report/tables/*.md"""
import os, sys, json, csv, glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FIG = os.path.join(ROOT, 'report', 'figures'); TAB = os.path.join(ROOT, 'report', 'tables')
os.makedirs(FIG, exist_ok=True); os.makedirs(TAB, exist_ok=True)

# ---- style: validated categorical palette (dataviz reference instance), recessive axes, 2px lines
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
C = dict(blue='#257de0', orange='#f47230', aqua='#00b894', yellow='#f2a600', magenta='#ee7fac',
         green='#008a17', violet='#6a4ce2', red='#ec4647')
FMT_COLOR = {'f64': INK, 'f32': C['blue'], 'bf16': C['orange'], 'fp16': C['aqua'], 'p32e2': C['violet'],
             'p16e2': C['green'], 'p16e1': C['magenta'], 'p8e2': C['red'], 'p8e1': C['red'], 'p8e0': C['red']}
FMT_LABEL = {'f64': 'float64', 'f32': 'float32', 'bf16': 'bfloat16', 'fp16': 'float16', 'p32e2': 'posit32 (es2)',
             'p16e2': 'posit16 (es2)', 'p16e1': 'posit16 (es1)', 'p8e2': 'posit8 (es2)', 'p8e1': 'posit8 (es1)', 'p8e0': 'posit8 (es0)'}
POS_LABEL = {'f64': 'float64 pos', 'f32': 'float32 pos', 'fix32': 'fixed32 pos', 'fix64': 'fixed64 pos'}
ACC_MARK = {'native': ('o', 'none'), 'quire': ('o', 'full'), 'fix64': ('s', 'full'), 'exact': ('o', 'full')}
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
                     'axes.spines.top': False, 'axes.spines.right': False, 'lines.linewidth': 2,
                     'legend.frameon': False, 'figure.dpi': 110, 'savefig.dpi': 160, 'savefig.bbox': 'tight',
                     'axes.titlesize': 10, 'axes.titleweight': 'bold', 'axes.axisbelow': True})

def read_csv(path):
    if not os.path.exists(path): return []
    rows = list(csv.DictReader(open(path)))
    for r in rows:
        for k, v in r.items():
            if v in ('', 'None'): r[k] = None
            else:
                try: r[k] = float(v)
                except ValueError: r[k] = {'True': True, 'False': False}.get(v, v)
    return rows

def save(fig, name):
    fig.savefig(os.path.join(FIG, name)); plt.close(fig); print('wrote', name)

def table(name, header, rows):
    with open(os.path.join(TAB, name), 'w') as fh:
        fh.write('| ' + ' | '.join(header) + ' |\n|' + '---|' * len(header) + '\n')
        for r in rows: fh.write('| ' + ' | '.join(str(x) for x in r) + ' |\n')
    print('wrote', name)

def fmt_e(x, d=1):
    if x is None or (isinstance(x, float) and not np.isfinite(x)): return '-'
    return f'{x:.{d}e}'

LJ = read_csv(os.path.join(ROOT, 'results', 'lj', 'metrics.csv'))
ML = read_csv(os.path.join(ROOT, 'results', 'mlip', 'metrics.csv'))
LJF = read_csv(os.path.join(ROOT, 'results', 'lj', 'force_rmse.csv'))
MLF = read_csv(os.path.join(ROOT, 'results', 'mlip', 'force_rmse.csv'))
HW = read_csv(os.path.join(ROOT, 'hw', 'results', 'hw_cost.csv'))
LJSPREAD = json.load(open(os.path.join(ROOT, 'results', 'lj', 'reference_spread.json'))) if os.path.exists(os.path.join(ROOT, 'results', 'lj', 'reference_spread.json')) else None
MLSPREAD = json.load(open(os.path.join(ROOT, 'results', 'mlip', 'reference_spread.json'))) if os.path.exists(os.path.join(ROOT, 'results', 'mlip', 'reference_spread.json')) else None

def lj(pos, comp, acc, tag='grid', steps=10000):
    for r in LJ:
        if r['name'] == f'{tag}__{pos}__{comp}__{acc}__s1__n{steps}': return r
    return None

def series(system, name):
    f = os.path.join(ROOT, 'results', system, 'series', name + '.npz')
    return np.load(f) if os.path.exists(f) else None

def drift_floor(rows, prefix):
    ref = [abs(r['drift']) for r in rows if r['name'].startswith(prefix) and r['drift'] is not None]
    return (min(ref), max(ref)) if ref else None

# ---------------------------------------------------------------- Fig 1: LJ energy traces
def fig_lj_traces():
    sel = [('f64', 'f64', 'native', 'float64 reference'), ('f32', 'f32', 'native', 'float32 everywhere'),
           ('f64', 'bf16', 'native', 'bfloat16 forces'), ('f64', 'fp16', 'native', 'float16 forces'),
           ('f64', 'p16e2', 'native', 'posit16 forces, native sum'), ('f64', 'p16e2', 'quire', 'posit16 forces, quire'),
           ('f64', 'p8e2', 'quire', 'posit8 forces, quire')]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw=dict(width_ratios=[1.4, 1]))
    for pos, comp, acc, lab in sel:
        r = lj(pos, comp, acc); s = series('lj', r['name']) if r else None
        if s is None: continue
        ls = '-' if acc != 'quire' else (0, (4, 1.5))
        for ax in axes:
            ax.plot(s['t'], (s['E'] - s['E'][0]) / 256, color=FMT_COLOR[comp], ls=ls, lw=1.6 if comp != 'f64' else 2.2, label=lab)
    axes[0].set_xlabel('time (τ)'); axes[0].set_ylabel('(E(t) − E(0)) / N   (ε)'); axes[0].set_title('LJ argon NVE, 256 atoms: total energy')
    axes[0].set_yscale('symlog', linthresh=1e-3); axes[0].set_ylim(-2e-3, 3.0)
    r8 = lj('f64', 'p8e2', 'quire')
    if r8 and r8['t_instab'] is not None:
        axes[0].annotate(f"posit8 blows up at t = {r8['t_instab']:.2f} τ (E → 10¹⁹ ε/atom)", (r8['t_instab'], 2.0), xytext=(8, 1.2),
                         fontsize=7.5, color=INK, arrowprops=dict(arrowstyle='->', color=INK2, lw=0.8), va='center')
    axes[1].set_ylim(-3e-3, 3e-3); axes[1].set_xlabel('time (τ)'); axes[1].set_title('zoom: |ΔE/N| < 3·10⁻³ ε')
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=7.5, loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.17))
    save(fig, 'fig1_lj_energy_traces.png')

# ---------------------------------------------------------------- Fig 2: LJ drift heatmap (position x compute x accumulation)
def fig_lj_heatmap():
    comps = ['f64', 'f32', 'p32e2', 'bf16', 'fp16', 'p16e2', 'p16e1']
    cols = [(p, a) for p in ['f64', 'f32', 'fix32', 'fix64'] for a in ['native', 'quire']]
    M = np.full((len(comps), len(cols)), np.nan); txt = [['' for _ in cols] for _ in comps]
    for i, c in enumerate(comps):
        for j, (p, a) in enumerate(cols):
            r = lj(p, c, a if not (c == 'f64') else 'native')
            if c == 'f64' and a == 'quire': r = None
            if r and r['drift'] is not None:
                M[i, j] = np.log10(abs(r['drift'])); txt[i][j] = f"{abs(r['drift']):.0e}"
                if r['t_instab'] is not None: txt[i][j] = 'unstable'
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    im = ax.imshow(M, cmap='Blues', vmin=-8, vmax=-3, aspect='auto')
    for i in range(len(comps)):
        for j in range(len(cols)):
            v = M[i, j]
            ax.text(j, i, txt[i][j] or 'n/a', ha='center', va='center', fontsize=7.5, color='white' if (np.isfinite(v) and v > -5.2) else INK)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels([f"{POS_LABEL[p].replace(' pos','')}\n{a}" for p, a in cols], fontsize=7.5)
    ax.set_yticks(range(len(comps))); ax.set_yticklabels([FMT_LABEL[c] for c in comps])
    ax.grid(False); ax.set_xlabel('position/velocity format · force accumulation'); ax.set_ylabel('force-evaluation format')
    ax.set_title('LJ: |energy drift| per atom per τ (50 τ runs; log colour, darker = worse)')
    cb = fig.colorbar(im, ax=ax, fraction=0.03); cb.set_label('log₁₀ |drift|  (ε / atom / τ)')
    save(fig, 'fig2_lj_drift_heatmap.png')
    rows = []
    for i, c in enumerate(comps):
        rows.append([FMT_LABEL[c]] + [txt[i][j] or 'n/a' for j in range(len(cols))])
    table('lj_drift_grid.md', ['force format'] + [f'{p}/{a}' for p, a in cols], rows)

# ---------------------------------------------------------------- Fig 3: H2 accumulation vs format
def fig_h2():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    comps = ['f32', 'p32e2', 'bf16', 'fp16', 'p16e2', 'p16e1', 'p8e2', 'p8e1', 'p8e0']
    ax = axes[0]
    for k, c in enumerate(comps):
        for a, dx in [('native', -0.2), ('quire', 0.0), ('fix64', 0.2)]:
            r = lj('f64', c, a)
            if not r or r['drift'] is None: continue
            y = abs(r['drift']); m, fill = ACC_MARK[a]
            unstable = r['t_instab'] is not None
            ax.plot(k + dx, y, marker='x' if unstable else m, ms=7, color=FMT_COLOR[c], mfc=FMT_COLOR[c] if fill == 'full' else 'white', mew=1.6, ls='none')
    fl = drift_floor(LJ, 'grid__f64__f64__native__s1__n10000')
    if fl: ax.axhspan(fl[0], fl[1], color=GRID, zorder=0); ax.text(len(comps) - 0.5, fl[1] * 1.3, 'float64 replicas', ha='right', fontsize=7, color=INK2)
    ax.set_yscale('log'); ax.set_xticks(range(len(comps))); ax.set_xticklabels([FMT_LABEL[c].replace(' (', '\n(') for c in comps], fontsize=7)
    ax.set_ylabel('|drift|  (ε / atom / τ)'); ax.set_title('LJ (float64 positions): accumulation vs force format')
    for a, lab in [('native', 'native sum'), ('quire', 'quire (exact)'), ('fix64', '64-bit fixed-point sum')]:
        m, fill = ACC_MARK[a]; ax.plot([], [], marker=m, color=INK2, mfc=INK2 if fill == 'full' else 'white', ls='none', label=lab)
    ax.plot([], [], marker='x', color=INK2, ls='none', label='unstable (drift before blow-up)')
    ax.legend(fontsize=7, loc='upper left')
    ax = axes[1]
    mcomps = ['f64', 'f32', 'p32e2', 'bf16', 'fp16', 'p16e2', 'p16e1']
    rows = []
    for k, c in enumerate(mcomps):
        for a, dx in ([('native', 0.0)] if c == 'f64' else [('native', -0.12), ('quire', 0.12)]):
            des = []
            for r in ML:
                if r['reverse'] or r.get('mode') != 'full' or r['pos'] != 'f64' or r['compute'] != c or r['acc'] != a: continue
                if not (r['name'].startswith('grid__') or r['name'].startswith('repfull__')): continue
                d_ = de_trunc('mlip', r, 108)
                if np.isfinite(d_): des.append(d_)
            if not des: continue
            des = np.array(des); m, fill = ACC_MARK[a]
            ax.plot([k + dx] * len(des), des, marker=m, ms=5, color=FMT_COLOR[c], mfc=FMT_COLOR[c] if fill == 'full' else 'white', mew=1.4, ls='none', alpha=0.85)
            ax.plot([k + dx - 0.1, k + dx + 0.1], [np.exp(np.mean(np.log(des)))] * 2, color=INK, lw=1.5)
            rows.append([FMT_LABEL[c], a, len(des), fmt_e(float(np.exp(np.mean(np.log(des)))), 2), fmt_e(des.min(), 1) + ' – ' + fmt_e(des.max(), 1)])
    ax.set_yscale('log'); ax.set_xticks(range(len(mcomps))); ax.set_xticklabels([FMT_LABEL[c].replace(' (', '\n(') for c in mcomps], fontsize=7)
    ax.set_ylabel('energy diffusion D_E (eV²/atom²/ps)'); ax.set_title('Cu MLIP, whole pipeline in format (replicas)')
    table('mlip_full_DE.md', ['format (whole pipeline)', 'accumulation', 'n runs', 'geo-mean D_E', 'range'], rows)
    save(fig, 'fig3_h2_accumulation_vs_format.png')

# ---------------------------------------------------------------- Fig 4: force error
def fig_force():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
    comps = ['f32', 'p32e2', 'bf16', 'fp16', 'p16e2', 'p16e1', 'p8e2', 'p8e1', 'p8e0']
    ax = axes[0]
    for k, c in enumerate(comps):
        for a, dx in [('native', -0.2), ('quire', 0.0), ('fix64', 0.2)]:
            r = next((r for r in LJF if r['pos'] == 'f64' and r['compute'] == c and r['acc'] == a), None)
            if not r: continue
            m, fill = ACC_MARK[a]
            ax.plot(k + dx, r['rel_rmse'], marker=m, ms=7, color=FMT_COLOR[c], mfc=FMT_COLOR[c] if fill == 'full' else 'white', mew=1.6, ls='none')
    for c in ['fp16', 'bf16', 'p16e2', 'p8e2']:
        r = next((r for r in LJF if r['compute'] == c + '_storeonly'), None)
        if r: ax.plot(comps.index(c) + 0.35, r['rel_rmse'], marker='D', ms=5, color=INK2, ls='none')
    ax.plot([], [], marker='D', color=INK2, ls='none', label='load/store-only rounding (trap)')
    for a, lab in [('native', 'native sum'), ('quire', 'quire'), ('fix64', 'fixed64 sum')]:
        m, fill = ACC_MARK[a]; ax.plot([], [], marker=m, color=INK2, mfc=INK2 if fill == 'full' else 'white', ls='none', label=lab)
    ax.legend(fontsize=7, loc='upper left'); ax.set_yscale('log'); ax.set_xticks(range(len(comps)))
    ax.set_xticklabels([FMT_LABEL[c].replace(' (', '\n(') for c in comps], fontsize=7)
    ax.set_ylabel('relative force RMSE vs float64'); ax.set_title('LJ: force error (20 liquid snapshots)')
    ax = axes[1]
    mcomps = ['f32', 'p32e2', 'bf16', 'fp16', 'p16e2', 'p16e1']
    for k, c in enumerate(mcomps):
        for a, dx in [('native', -0.2), ('quire', 0.0), ('fix64', 0.2)]:
            r = next((r for r in MLF if r['set'] == 'nve_liquid' and r['mode'] == 'full' and r['compute'] == c and r['acc'] == a), None)
            if not r: continue
            m, fill = ACC_MARK[a]
            ax.plot(k + dx, r['rel_rmse'], marker=m, ms=7, color=FMT_COLOR[c], mfc=FMT_COLOR[c] if fill == 'full' else 'white', mew=1.6, ls='none')
    me = next((r for r in MLF if r['set'] == 'emt_test' and r['mode'] == 'full' and r['compute'] == 'f64'), None)
    if me and me.get('rmse_vs_emt_eV_A'):
        tr = json.load(open(os.path.join(ROOT, 'results', 'mlip', 'train_report.json')))
        lvl = me['rmse_vs_emt_eV_A'] / tr['test_F_rms_eV_A']
        ax.axhline(lvl, color=INK2, lw=1); ax.text(len(mcomps) - 0.6, lvl * 1.15, 'model error vs EMT (float64 MLIP)', ha='right', fontsize=7, color=INK2)
    ax.set_yscale('log'); ax.set_xticks(range(len(mcomps))); ax.set_xticklabels([FMT_LABEL[c].replace(' (', '\n(') for c in mcomps], fontsize=7)
    ax.set_ylabel('relative force RMSE vs float64 MLIP'); ax.set_title('Cu MLIP: force error (whole pipeline in format)')
    save(fig, 'fig4_force_error.png')

# ---------------------------------------------------------------- Fig 5: reversibility
def fig_rev():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
    FLOOR = 1e-20
    ax = axes[0]
    combos = [('f64', 'f64', 'native', '-'), ('f64', 'f32', 'native', '-'), ('f64', 'bf16', 'native', '-'), ('f64', 'p16e2', 'quire', '-'),
              ('f32', 'f32', 'native', ':'), ('f32', 'p16e2', 'quire', ':')]
    for pos, c, a, ls in combos:
        pts = sorted((r['steps'], max(r['rev_pos_rms'], FLOOR)) for r in LJ if r['reverse'] and r['pos'] == pos and r['compute'] == c and r['acc'] == a)
        if not pts: continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], ls=ls, marker='o', ms=5, color=FMT_COLOR[c], lw=1.6,
                label=f"{POS_LABEL[pos]} · {FMT_LABEL[c]} forces" + (' · quire' if a == 'quire' else ''))
    fx = [r for r in LJ if r['reverse'] and r['pos'].startswith('fix')]
    if fx and all(r['rev_bitwise'] for r in fx):
        ax.plot(sorted({r['steps'] for r in fx}), [FLOOR] * len({r['steps'] for r in fx}), color=INK, lw=3, marker='s', ms=5,
                label=f'fixed32/fixed64 pos · any force format ({len(fx)} runs): bitwise 0')
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_ylim(FLOOR / 10, 30)
    ax.set_xlabel('N (steps forward, then N back)'); ax.set_ylabel('RMS |x(0) − x(2N)|  (σ)'); ax.set_title('LJ time reversibility')
    ax.legend(fontsize=6.3, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2)
    ax = axes[1]
    mc = [('f64', 'native', None, INK, 'float64'), ('p16e2', 'native', None, C['green'], 'posit16 es2, native'),
          ('p16e2', 'quire', None, C['green'], 'posit16 es2, quire'), (None, None, 'int8', C['yellow'], 'int8 network'),
          (None, None, 'p8e2s', C['red'], 'scaled posit8 network')]
    for c, a, nn, col, lab in mc:
        sel = [r for r in ML if r['reverse'] and r['pos'] == 'f64' and ((nn and r.get('nn') == nn) or (not nn and r.get('mode') == 'full' and r['compute'] == c and r['acc'] == a))]
        pts = sorted((r['steps'], max(r['rev_pos_rms'], FLOOR)) for r in sel)
        if pts: ax.plot([p[0] for p in pts], [p[1] for p in pts], marker='o', ms=5, color=col, lw=1.6, ls='-' if a != 'quire' else (0, (4, 1.5)), label='float64 pos · ' + lab)
    fx = [r for r in ML if r['reverse'] and r['pos'] == 'fix64']
    if fx and all(r['rev_bitwise'] for r in fx):
        ns = sorted({r['steps'] for r in fx}); ax.plot(ns, [FLOOR] * len(ns), color=INK, lw=3, marker='s', ms=5, label=f'fixed64 pos · all {len(fx)} runs: bitwise 0')
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_ylim(FLOOR / 10, 1e-9)
    ax.set_xlabel('N (steps forward, then N back)'); ax.set_ylabel('RMS |x(0) − x(2N)|  (Å)'); ax.set_title('Cu MLIP time reversibility')
    ax.legend(fontsize=6.3, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2)
    save(fig, 'fig5_reversibility.png')

# ---------------------------------------------------------------- Fig 6: observables
def fig_obs():
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), gridspec_kw=dict(width_ratios=[1, 1.1, 1.1]))
    ax = axes[0]
    for pos, comp, acc in [('f64', 'f64', 'native'), ('f64', 'fp16', 'native'), ('f64', 'p16e2', 'quire'), ('f64', 'p8e2', 'quire')]:
        r = lj(pos, comp, acc); s = series('lj', r['name']) if r else None
        if s is None or 'g' not in s: continue
        ax.plot(s['r'], s['g'], color=FMT_COLOR[comp], lw=1.5 if comp != 'f64' else 2.5, label=FMT_LABEL[comp] + (' + quire' if acc == 'quire' else ''))
    ax.set_xlabel('r (σ)'); ax.set_ylabel('g(r)'); ax.set_title('LJ radial distribution'); ax.legend(fontsize=7); ax.set_xlim(0.8, 3.3)
    for ax, rows, spread, prefix, unit in [(axes[1], LJ, LJSPREAD, 'grid__f64__', 'LJ'), (axes[2], ML, MLSPREAD, 'grid__f64__', 'Cu MLIP')]:
        if not spread: continue
        sel = [r for r in rows if r['name'].startswith(prefix) and not r['reverse'] and r.get('D_reldev') is not None and '__p' not in r['name'].split('__n')[-1]]
        sel = [r for r in sel if r['steps'] in (10000, 5000) and r['pos'] == 'f64' and (r.get('mode') != 'quant' or r.get('nnacc') == 'exact')]
        labs, vals, cols = [], [], []
        for r in sorted(sel, key=lambda r: r['D_reldev']):
            if r.get('mode') == 'quant': labs.append(f"NN {r['nn']} ({r['nnacc']})"); cols.append(C['yellow'])
            else:
                c = r['compute'].replace('_storeonly', ''); labs.append(FMT_LABEL.get(c, c) + f" · {r['acc']}" + (' · store-only' if 'storeonly' in r['compute'] else '')); cols.append(FMT_COLOR.get(c, INK2))
            vals.append(100 * r['D_reldev'])
        sd = 100 * spread['D_ref_std'] / spread['D_ref_mean']
        ax.axvspan(-2 * sd, 2 * sd, color=GRID, zorder=0)
        ax.barh(range(len(vals)), vals, color=cols, height=0.6)
        ax.set_yticks(range(len(vals))); ax.set_yticklabels(labs, fontsize=6.5); ax.set_xlabel('D deviation from float64 mean (%)')
        ax.set_title(f'{unit}: D vs float64 mean\n(float64 positions; grey = ±2σ of float64 replicas)', fontsize=9)
    save(fig, 'fig6_observables.png')

# ---------------------------------------------------------------- Fig 7: H3 8-bit MLIP
def fig_h3():
    schemes = ['f32', 'bf16', 'fp16', 'p16e2', 'int8', 'mxint8', 'mxfp8', 'fp8', 'p8e0', 'p8e1', 'p8e2', 'p8e0s', 'p8e1s', 'p8e2s']
    lab = {'f32': 'float32', 'bf16': 'bfloat16', 'fp16': 'float16', 'p16e2': 'posit16 es2', 'int8': 'int8 (per-ch. W, static act.)',
           'mxint8': 'MXINT8', 'mxfp8': 'MXFP8 (E4M3)', 'fp8': 'FP8 E4M3 (unscaled)', 'p8e0': 'posit8 es0', 'p8e1': 'posit8 es1',
           'p8e2': 'posit8 es2', 'p8e0s': 'posit8 es0 + pow2 scale', 'p8e1s': 'posit8 es1 + pow2 scale', 'p8e2s': 'posit8 es2 + pow2 scale'}
    fam = lambda s: C['green'] if s.startswith('p') else (C['yellow'] if 'int' in s else (C['orange'] if 'mx' in s or s == 'fp8' else C['blue']))
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    rows_t = []
    for k, s in enumerate(schemes):
        for acc, dy in [('exact', -0.15), ('native', 0.15)]:
            f = next((r for r in MLF if r['set'] == 'nve_liquid' and r['nn'] == s and r['nnacc'] == acc), None)
            m = next((r for r in ML if r['name'] == f'grid__f64__nn-{s}__{acc}__n5000'), None)
            if not f and not m: continue
            mk, fill = ACC_MARK[acc]; mfc = fam(s) if fill == 'full' else 'white'
            if f: axes[0].plot(f['rel_rmse'], k + dy, marker=mk, color=fam(s), mfc=mfc, ms=7, mew=1.6, ls='none')
            reps = mlip_reps(f'grid__f64__nn-{s}__{acc}__n5000')
            des = np.array([d for _, d in reps if np.isfinite(d)])
            if len(des):
                axes[1].plot(des, [k + dy] * len(des), marker=mk, color=fam(s), mfc=mfc, ms=5, mew=1.2, ls='none', alpha=0.8)
                axes[1].plot([np.exp(np.mean(np.log(des)))] * 2, [k + dy - 0.25, k + dy + 0.25], color=INK, lw=1.5)
            if m and m['t_instab'] is not None:
                axes[1].plot(1e-5, k + dy, marker='x', color=fam(s), ms=7, mew=1.6, ls='none')
            if m and m.get('D_reldev') is not None:
                axes[2].plot(100 * m['D_reldev'], k + dy, marker=mk, color=fam(s), mfc=mfc, ms=7, mew=1.6, ls='none')
            rows_t.append([lab[s], acc, fmt_e(f['rel_rmse'] if f else None, 2), fmt_e(m['drift'] if m else None, 1),
                           (fmt_e(float(np.exp(np.mean(np.log(des)))), 2) + f' (n={len(des)})') if len(des) else '-',
                           '-' if not m or m['t_instab'] is None else f"{m['t_instab']:.2f} ps",
                           '-' if not m or m.get('D_reldev') is None else f"{100*m['D_reldev']:+.1f}%"])
    axes[0].set_yticks(range(len(schemes))); axes[0].set_yticklabels([lab[s] for s in schemes]); axes[0].invert_yaxis()
    axes[0].set_xscale('log'); axes[0].set_xlabel('relative force RMSE vs float64 MLIP'); axes[0].set_title('force error')
    ref = np.array([d for _, d in mlip_reps('grid__f64__f64__native__n5000') if np.isfinite(d)])
    if len(ref): axes[1].axvspan(ref.min(), ref.max(), color=GRID, zorder=0)
    axes[1].set_xscale('log'); axes[1].set_xlabel('energy diffusion D_E (eV²/atom²/ps); × = unstable')
    axes[1].set_title('NVE energy random walk (10 ps, replicas)')
    if MLSPREAD:
        sd = 100 * MLSPREAD['D_ref_std'] / MLSPREAD['D_ref_mean']; axes[2].axvspan(-2 * sd, 2 * sd, color=GRID, zorder=0)
    axes[2].set_xlabel('D deviation (%)'); axes[2].set_title('diffusion coefficient')
    for a, l in [('exact', 'exact (quire/int32) accumulation'), ('native', 'native accumulation')]:
        mk, fill = ACC_MARK[a]; axes[0].plot([], [], marker=mk, color=INK2, mfc=INK2 if fill == 'full' else 'white', ls='none', label=l)
    axes[0].legend(fontsize=7, loc='lower right')
    fig.suptitle('H3: Cu MLIP network at 8 bits (geometry/descriptors float32; four mat-vec products quantized)', fontsize=10, fontweight='bold')
    save(fig, 'fig7_mlip_8bit.png')
    table('mlip_8bit.md', ['NN operand format', 'accumulation', 'rel. force RMSE', 'drift seed 1 (eV/atom/ps)', 'geo-mean D_E (eV²/atom²/ps)', 'instability', 'D dev.'], rows_t)

# ---------------------------------------------------------------- Fig 8: long runs (H1)
def fig_long():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
    for r in LJ:
        if not r['name'].startswith('long__'): continue
        s = series('lj', r['name']);
        if s is None: continue
        _, pos, comp, acc = r['name'].split('__')[:4]
        ls = (0, (1, 1.2)) if pos == 'fix32' else ('-' if (acc == 'quire' or comp in ('f64', 'f32')) else (0, (3, 1.5)))
        axes[0].plot(s['t'], (s['E'] - s['E'][0]) / 256, color=FMT_COLOR[comp], ls=ls, lw=1.4 if comp not in ('f64', 'f32') else 2.0,
                     label=f'{POS_LABEL[pos]} · {FMT_LABEL[comp]} · {acc}')
    axes[0].set_xlabel('time (τ)'); axes[0].set_ylabel('(E − E₀)/N (ε)'); axes[0].set_title('LJ long runs (250 τ)'); axes[0].legend(fontsize=6)
    for r in ML:
        if not r['name'].startswith('long__'): continue
        s = series('mlip', r['name'])
        if s is None: continue
        parts = r['name'].split('__')
        NNC = {'int8': C['yellow'], 'mxint8': C['orange'], 'p8e1s': C['violet']}
        if r['mode'] == 'quant': lab, col, ls = f"{POS_LABEL[r['pos']]} · network {r['nn']}", NNC.get(r['nn'], C['red']), '-'
        else: lab, col, ls = (f"{POS_LABEL[r['pos']]} · {FMT_LABEL[r['compute']]} · {r['acc']}", FMT_COLOR[r['compute']],
                              '-' if (r['acc'] == 'quire' or r['compute'] in ('f64', 'f32')) else (0, (3, 1.5)))
        if r.get('t_fuse') is not None: lab += f"  (atoms fused at {r['t_fuse']:.0f} ps ×)"
        axes[1].plot(s['t'], (s['E'] - s['E'][0]) / 108, color=col, ls=ls, lw=1.4 if r['compute'] not in ('f64', 'f32') or r['mode'] == 'quant' else 2.0, label=lab)
        if r.get('t_fuse') is not None:
            k = int(np.argmin(np.abs(s['t'] - r['t_fuse']))); axes[1].plot(s['t'][k], (s['E'][k] - s['E'][0]) / 108, marker='x', ms=10, mew=2, color=INK)
    axes[1].set_xlabel('time (ps)'); axes[1].set_ylabel('(E − E₀)/N (eV)'); axes[1].set_title('Cu MLIP long runs (30 ps)'); axes[1].legend(fontsize=6)
    save(fig, 'fig8_long_runs.png')

# ---------------------------------------------------------------- Fig 9: Pareto (fidelity vs hardware cost)
def hw_cost(fmt_key, unit):
    # only units that passed verification (the PACoGen posit cores are not standard-conforming; see hw/README.md)
    for r in HW:
        if r.get('format') == fmt_key and r.get('unit') == unit and str(r.get('verified', '')).startswith('yes'): return r
    return None

def fig_pareto():
    if not HW: print('no hw results yet'); return
    # map emulated configurations to synthesized units: one MAC (multiply + accumulate) per format
    cands = [('float32', 'f32', 'native', 'fp32', 'mac'), ('bfloat16', 'bf16', 'native', 'bf16', 'mac'), ('float16', 'fp16', 'native', 'fp16', 'mac'),
             ('posit32', 'p32e2', 'native', 'posit32_2', 'mac'), ('posit16 es2', 'p16e2', 'native', 'posit16_2', 'mac'),
             ('posit16 es1', 'p16e1', 'native', 'posit16_1', 'mac'), ('posit8 es2', 'p8e2', 'native', 'posit8_2', 'mac'),
             ('posit8 es0', 'p8e0', 'native', 'posit8_0', 'mac'),
             ('posit16 es2 + quire', 'p16e2', 'quire', 'posit16_2', 'quire_mac'), ('posit32 + quire', 'p32e2', 'quire', 'posit32_2', 'quire_mac'),
             ('posit8 es2 + quire', 'p8e2', 'quire', 'posit8_2', 'quire_mac'), ('float16 + Kulisch', 'fp16', 'quire', 'fp16', 'kulisch_mac'),
             ('bfloat16 + Kulisch', 'bf16', 'quire', 'bf16', 'kulisch_mac')]
    pts = []
    for lab, comp, acc, hf, unit in cands:
        h = hw_cost(hf, unit); f = next((r for r in LJF if r['pos'] == 'f64' and r['compute'] == comp and r['acc'] == acc), None)
        d = lj('f64', comp, acc)
        RS = rep_stats(); de = np.nan
        if ('f64', comp, acc) in RS: de = float(np.exp(np.mean(np.log([x[5] for x in RS[('f64', comp, acc)]]))))
        elif d and d['t_instab'] is None:
            s_ = series('lj', d['name']); de = energy_walk(s_['t'], s_['E'], 256)[3]
        if h and f and h.get('nand2_eq'): pts.append((lab, comp, acc, float(h['nand2_eq']), f['rel_rmse'], de, d and d['t_instab'] is not None))
    if not pts: print('pareto: no matching hw rows'); return
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, k, yl in [(axes[0], 4, 'LJ relative force RMSE'), (axes[1], 5, 'LJ energy diffusion D_E (ε²/atom²/τ)')]:
        P = sorted(pts, key=lambda p: p[3])
        best, front = np.inf, []
        for p in P:
            if np.isfinite(p[k]) and p[k] < best and not p[6]: best = p[k]; front.append(p)
        ax.plot([p[3] for p in front], [p[k] for p in front], color=GRID, lw=6, zorder=0, solid_capstyle='round')
        for p in pts:
            m, fill = ACC_MARK[p[2]]
            ax.plot(p[3], p[k], marker='x' if p[6] else m, ms=8, color=FMT_COLOR[p[1]], mfc=FMT_COLOR[p[1]] if fill == 'full' else 'white', mew=1.6, ls='none')
            off = {'posit8 es0': (4, -11), 'float16': (5, -11), 'posit16 es1': (5, -11)}.get(p[0], (5, 3)) if k == 4 else (5, 3)
            ax.annotate(p[0], (p[3], p[k]), textcoords='offset points', xytext=off, fontsize=6.5, color=INK)
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('MAC unit cost (NAND2-equivalent gates, Yosys; proxy)'); ax.set_ylabel(yl)
    axes[0].set_title('fidelity vs hardware cost: force error'); axes[1].set_title('fidelity vs hardware cost: energy random walk\n(stable configurations; replica geo-mean where available)', fontsize=9)
    save(fig, 'fig9_pareto.png')
    # 8-bit MLIP network: MAC cost per format vs force error of the quantized network
    nn = [('int8 + int32 acc', 'int8', 'exact', 'int8', 'mac'), ('MXINT8 (per element)', 'mxint8', 'exact', 'mxint8', 'mac_per_element'),
          ('MXFP8 (per element)', 'mxfp8', 'exact', 'mxfp8_e4m3', 'mac_per_element'), ('posit8 es2, native', 'p8e2', 'native', 'posit8_2', 'mac'),
          ('posit8 es2 + quire', 'p8e2', 'exact', 'posit8_2', 'quire_mac'), ('posit8 es0, native', 'p8e0', 'native', 'posit8_0', 'mac'),
          ('scaled posit8 es2 + quire', 'p8e2s', 'exact', 'posit8_2', 'quire_mac'), ('scaled posit8 es2, native', 'p8e2s', 'native', 'posit8_2', 'mac'),
          ('FP8 E4M3, native', 'fp8', 'native', 'fp8_e4m3', 'mac'), ('bfloat16, native', 'bf16', 'native', 'bf16', 'mac'),
          ('float16, native', 'fp16', 'native', 'fp16', 'mac'), ('float32, native', 'f32', 'native', 'fp32', 'mac')]
    q = []
    for lab, s_, acc, hf, unit in nn:
        h = hw_cost(hf, unit); f = next((r for r in MLF if r['set'] == 'nve_liquid' and r['nn'] == s_ and r['nnacc'] == acc), None)
        if h and f: q.append((lab, s_, acc, float(h['nand2_eq']), f['rel_rmse']))
    if q:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
        fam = lambda s: C['green'] if s.startswith('p') else (C['yellow'] if 'int' in s else (C['orange'] if 'mx' in s or s == 'fp8' else C['blue']))
        offs = {'scaled posit8 es2, native': (5, -11), 'scaled posit8 es2 + quire': (5, -11), 'FP8 E4M3, native': (-20, 7), 'MXINT8 (per element)': (-30, -12)}
        q2 = []
        for lab, s_, acc, x, y in q:
            reps = mlip_reps(f'grid__f64__nn-{s_}__{acc}__n5000'); des = [d for _, d in reps if np.isfinite(d)]
            unstable = any(r['t_instab'] is not None for r, _ in reps)
            de = float(np.exp(np.mean(np.log(des)))) if des and not unstable else np.nan
            q2.append((lab, s_, acc, x, y, de, unstable))
        for ax, k, yl in [(axes[0], 4, 'relative force RMSE (Cu MLIP, network quantized)'), (axes[1], 5, 'energy diffusion D_E (eV²/atom²/ps), replica geo-mean')]:
            for p in q2:
                m, fill = ACC_MARK[p[2]]
                if k == 5 and not np.isfinite(p[5]):
                    continue
                ax.plot(p[3], p[k], marker=m, ms=8, color=fam(p[1]), mfc=fam(p[1]) if fill == 'full' else 'white', mew=1.6, ls='none')
                ax.annotate(p[0], (p[3], p[k]), textcoords='offset points', xytext=offs.get(p[0], (5, 3)), fontsize=6.5)
            ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('MAC cost (NAND2-eq, Yosys proxy)'); ax.set_ylabel(yl)
        axes[0].set_title('network formats: force error vs MAC cost')
        axes[1].set_title('network formats: energy random walk vs MAC cost\n(unstable configurations omitted)', fontsize=9)
        save(fig, 'fig10_pareto_nn8.png')
        table('pareto_nn8.md', ['NN format', 'MAC NAND2-eq', 'rel. force RMSE', 'D_E (geo-mean)', 'unstable in any replica'],
              [[p[0], f'{p[3]:.0f}', fmt_e(p[4], 2), fmt_e(p[5], 2), 'yes' if p[6] else 'no'] for p in sorted(q2, key=lambda t: t[3])])
    table('pareto_points.md', ['configuration', 'MAC NAND2-eq', 'LJ rel. force RMSE', 'LJ D_E', 'unstable'],
          [[p[0], f'{p[3]:.0f}', fmt_e(p[4], 2), fmt_e(p[5], 1), 'yes' if p[6] else 'no'] for p in sorted(pts, key=lambda p: p[3])])

# ---------------------------------------------------------------- summary tables
def tables():
    rows = []
    for r in sorted([r for r in LJ if not r['reverse']], key=lambda r: r['name']):
        rows.append([r['name'].split('__')[0], r['pos'], r['compute'], r['acc'], fmt_e(r['drift']), fmt_e(r['fluct']),
                     '-' if r['t_instab'] is None else f"{r['t_instab']:.1f}", '-' if r.get('D') is None else f"{r['D']:.4f}",
                     '-' if r.get('D_reldev') is None else f"{100*r['D_reldev']:+.1f}%", fmt_e(r.get('rdf_rmsdev'), 1)])
    table('lj_all_runs.md', ['set', 'pos', 'force fmt', 'acc', 'drift ε/atom/τ', 'fluct ε/atom', 't_instab τ', 'D σ²/τ', 'D dev', 'RDF rms dev'], rows)
    rows = []
    for r in sorted([r for r in ML if not r['reverse']], key=lambda r: r['name']):
        rows.append([r['name'].split('__')[0], r['pos'], r['mode'], r['compute'], r['acc'], r.get('nn') or '', r.get('nnacc') or '', fmt_e(r['drift']), fmt_e(r['fluct']),
                     '-' if r['t_instab'] is None else f"{r['t_instab']:.2f}", '-' if r.get('D') is None else f"{r['D']:.3f}",
                     '-' if r.get('D_reldev') is None else f"{100*r['D_reldev']:+.1f}%", fmt_e(r.get('rdf_rmsdev'), 1)])
    table('mlip_all_runs.md', ['set', 'pos', 'mode', 'compute', 'acc', 'NN', 'NN acc', 'drift eV/atom/ps', 'fluct eV/atom', 't_instab ps', 'D Å²/ps', 'D dev', 'RDF rms dev'], rows)
    rows = [[r['name'].split('__')[-1], r['pos'], r['compute'] if r.get('mode') != 'quant' else 'NN ' + str(r['nn']), r['acc'], fmt_e(r['rev_pos_rms'], 2), fmt_e(r['rev_vel_rms'], 2), 'yes' if r['rev_bitwise'] else 'no']
            for r in sorted([r for r in LJ + ML if r['reverse']], key=lambda r: r['name'])]
    table('reversibility.md', ['N', 'pos', 'forces', 'acc', 'RMS Δx', 'RMS Δv', 'bitwise exact'], rows)
    rows = [[r['pos'], r['compute'], r['acc'], fmt_e(r['rel_rmse'], 2), fmt_e(r['max_abs'], 1)] for r in LJF if r['pos'] == 'f64']
    table('lj_force_rmse.md', ['pos', 'force format', 'acc', 'rel. RMSE', 'max |ΔF| (ε/σ)'], rows)
    rows = [[r['set'], r['mode'], r['compute'] if r['mode'] == 'full' else 'NN ' + r['nn'], r['acc'] if r['mode'] == 'full' else r['nnacc'], fmt_e(r['rel_rmse'], 2),
             fmt_e(r.get('rmse_vs_emt_eV_A'), 3)] for r in MLF]
    table('mlip_force_rmse.md', ['snapshot set', 'mode', 'format', 'acc', 'rel. RMSE vs f64 MLIP', 'RMSE vs EMT (eV/Å)'], rows)

def rep_stats():
    """drift / fluctuation statistics over independent initial states (seeds 1-4) for the H1/H2 configurations"""
    out = {}
    for r in LJ:
        if r['reverse'] or not r['name'].startswith('grid__') or r['steps'] != 10000 or '__p' in r['name'].split('__s')[-1]: continue
        seed = int(r['name'].split('__s')[1].split('__')[0])
        s_ = series('lj', r['name']); DE = energy_walk(s_['t'], s_['E'], 256)[3] if s_ is not None and r['t_instab'] is None else np.nan
        out.setdefault((r['pos'], r['compute'], r['acc']), []).append((seed, r['drift'], r['fluct'], r['abs_dE_end'], r['t_instab'], DE))
    return {k: v for k, v in out.items() if len(v) >= 3}

def fig_h1h2_replicas():
    S = rep_stats()
    if not S: print('no replica data yet'); return
    order = [('f64', 'f64', 'native'), ('f32', 'f32', 'native'), ('f64', 'fp16', 'native'), ('f64', 'fp16', 'quire'),
             ('f64', 'p16e2', 'native'), ('f64', 'p16e2', 'quire'), ('fix64', 'p16e2', 'quire'),
             ('f64', 'p16e1', 'native'), ('f64', 'p16e1', 'quire'), ('fix64', 'p16e1', 'quire')]
    order_all = [k for k in order if k in S]
    order = [k for k in order_all if k[0] != 'fix64']   # fix64-position runs are identical to float64-position ones (table keeps them)
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
    rows = []
    for k in order_all:
        if k not in order:
            v = S[k]; d = np.array([abs(x[1]) for x in v]); f = np.array([x[2] for x in v])
            rows.append([POS_LABEL[k[0]], FMT_LABEL[k[1]], k[2], len(v), fmt_e(float(np.exp(np.mean(np.log(d)))), 1), fmt_e(d.min(), 1) + ' – ' + fmt_e(d.max(), 1),
                         fmt_e(float(np.mean(f)), 2), fmt_e(float(np.mean([x[3] for x in v])), 1),
                         fmt_e(float(np.exp(np.mean(np.log([x[5] for x in v])))), 2), fmt_e(min(x[5] for x in v), 1) + ' – ' + fmt_e(max(x[5] for x in v), 1)])
    for i, k in enumerate(order):
        v = S[k]; d = np.array([abs(x[1]) for x in v]); f = np.array([x[2] for x in v]); de = np.array([x[5] for x in v])
        m, fill = ACC_MARK[k[2]]
        for ax, arr in [(axes[0], d), (axes[1], f), (axes[2], de)]:
            ax.plot([i] * len(arr), arr, marker=m, ls='none', ms=5, color=FMT_COLOR[k[1]], mfc=FMT_COLOR[k[1]] if fill == 'full' else 'white', alpha=0.85)
            ax.plot([i - 0.3, i + 0.3], [np.exp(np.mean(np.log(arr)))] * 2, color=INK, lw=1.5)
        rows.append([POS_LABEL[k[0]], FMT_LABEL[k[1]], k[2], len(v), fmt_e(float(np.exp(np.mean(np.log(d)))), 1), fmt_e(d.min(), 1) + ' – ' + fmt_e(d.max(), 1),
                     fmt_e(float(np.mean(f)), 2), fmt_e(float(np.mean([x[3] for x in v])), 1),
                     fmt_e(float(np.exp(np.mean(np.log([x[5] for x in v])))), 2), fmt_e(min(x[5] for x in v), 1) + ' – ' + fmt_e(max(x[5] for x in v), 1)])
    SH = {'f64': 'float64', 'f32': 'float32', 'fp16': 'fp16', 'p16e2': 'p16 es2', 'p16e1': 'p16 es1'}
    labs = [f"{SH[k[1]]}\n{k[2]}" + ('\nfix64 pos' if k[0] == 'fix64' else ('\nf32 pos' if k[0] == 'f32' else '')) for k in order]
    for ax in axes:
        ax.set_xticks(range(len(order))); ax.set_xticklabels(labs, fontsize=6.3); ax.set_yscale('log')
    axes[0].set_ylabel('|drift| (ε/atom/τ)'); axes[0].set_title('LJ: energy drift over 4 independent initial states')
    axes[1].set_ylabel('energy fluctuation (ε/atom)'); axes[1].set_title('energy fluctuation (float64 = integrator floor)')
    axes[2].set_ylabel('energy diffusion D_E (ε²/atom²/τ)'); axes[2].set_title('energy random-walk coefficient D_E')
    axes[0].plot([], [], color=INK, lw=1.5, label='geometric mean'); axes[0].legend(fontsize=7, loc='upper right')
    save(fig, 'fig11_lj_replicas_h1h2.png')
    table('lj_replicas.md', ['positions', 'forces', 'accumulation', 'n seeds', 'geo-mean |drift|', 'range', 'mean fluct', 'mean |ΔE_end|/N', 'geo-mean D_E', 'D_E range'], rows)

def energy_walk(t, E, n):
    """RMS energy change per atom vs lag (all time origins) and the exponent alpha of dE_rms ~ lag^alpha
    fitted over lags in [2%, 30%] of the run: alpha = 0.5 is a random walk (diffusing energy), alpha = 1 a systematic drift."""
    ok = np.isfinite(E); t, E = t[ok], E[ok] / n
    lags = np.unique(np.geomspace(1, len(E) // 2, 30).astype(int))
    rms = np.array([np.sqrt(np.mean((E[l:] - E[:-l]) ** 2)) for l in lags])
    dt = t[1] - t[0]; L = lags * dt
    sel = (L >= 0.02 * t[-1]) & (L <= 0.3 * t[-1])
    alpha = np.polyfit(np.log(L[sel]), np.log(rms[sel]), 1)[0] if sel.sum() > 3 else np.nan
    DE = np.mean(rms[sel] ** 2 / (2 * L[sel])) if sel.sum() else np.nan
    return L, rms, alpha, DE

def de_trunc(system, r, nat):
    s_ = series(system, r['name'])
    if s_ is None: return np.nan
    t, E = s_['t'], s_['E']
    if r.get('t_instab') is not None:
        keep = t < r['t_instab']
        if not keep.any() or t[keep][-1] < 2.0: return np.nan   # need at least 2 time units before the failure
        t, E = t[keep], E[keep]
    return energy_walk(t, E, nat)[3]

def fig_fusion():
    """atom-fusion events (pair distance < 1.5 A, i.e. the MLIP hole) per simulated time, by numerics group"""
    groups = {}
    for r in ML:
        if r['reverse'] or r['name'].startswith('probe__'): continue
        if r.get('mode') == 'quant':
            nn = r['nn']
            g = ('network ≥32-bit' if nn == 'f32' else 'network 16-bit (bf16/fp16/posit16)' if nn in ('bf16', 'fp16', 'p16e2')
                 else f"network 8-bit, {'exact' if r['nnacc'] == 'exact' else 'native'} accumulation")
        else:
            g = 'whole pipeline ≥32-bit (f64/f32/posit32)' if r['compute'] in ('f64', 'f32', 'p32e2') else 'whole pipeline 16-bit'
        s_ = series('mlip', r['name']); tend = float(s_['t'][-1]) if s_ is not None else 0.0
        ends = [x for x in (r.get('t_instab_energy'), r.get('t_fuse')) if x is not None]
        exposure = min(ends) if ends else tend
        ev = 1 if (r.get('t_fuse') is not None and (r.get('t_instab_energy') is None or r['t_fuse'] <= r['t_instab_energy'])) else 0
        G = groups.setdefault(g, dict(runs=0, events=0, ps=0.0, names=[]))
        G['runs'] += 1; G['events'] += ev; G['ps'] += exposure
        if ev: G['names'].append(r['name'].replace('grid__f64__', '').replace('__n5000', ''))
    rows = []
    for g in sorted(groups):
        G = groups[g]; rate = G['events'] / G['ps'] * 1000 if G['ps'] else np.nan
        ub = (3.0 if G['events'] == 0 else np.nan) / G['ps'] * 1000 if G['ps'] else np.nan
        rows.append([g, G['runs'], f"{G['ps']:.0f}", G['events'], f'{rate:.0f}' if G['events'] else f'0 (95% upper bound {ub:.0f})', ', '.join(G['names'])])
    table('mlip_fusion.md', ['numerics group', 'runs', 'simulated ps (to first failure)', 'fusion events', 'rate per ns', 'runs that fused'], rows)

def fig_fusion_probe():
    """dedicated fusion-rate probe: 60 x 10 ps per scheme from perturbed starts; exact Poisson 95% intervals"""
    from scipy.stats import chi2
    rows, rates = [], []
    for key, lab in [('probe__f64__f64__native', 'float64 (whole pipeline)'), ('probe__f64__nn-int8__exact', 'int8 network'),
                     ('probe__f64__nn-mxint8__exact', 'MXINT8 network')]:
        S = [r for r in ML if r['name'].startswith(key)]
        if not S: continue
        ev = sum(1 for r in S if r.get('t_fuse') is not None)
        ps = 0.0
        for r in S:
            s_ = series('mlip', r['name']); tend = float(s_['t'][-1])
            ps += r['t_fuse'] if r.get('t_fuse') is not None else tend
        lo = chi2.ppf(0.025, 2 * ev) / 2 if ev else 0.0; hi = chi2.ppf(0.975, 2 * ev + 2) / 2
        rows.append([lab, len(S), f'{ps:.0f}', ev, f'{1000 * ev / ps:.1f}', f'{1000 * lo / ps:.1f} – {1000 * hi / ps:.1f}'])
        rates.append((lab, ev, ps))
    if len(rates) == 3:
        from scipy.stats import binomtest
        e0, p0 = rates[0][1], rates[0][2]; e8 = rates[1][1] + rates[2][1]; p8 = rates[1][2] + rates[2][2]
        pv = binomtest(e0, e0 + e8, p0 / (p0 + p8), alternative='less').pvalue
        rows.append(['8-bit networks pooled vs float64', '', f'{p8:.0f} vs {p0:.0f}', f'{e8} vs {e0}', f'{1000*e8/p8:.1f} vs {1000*e0/p0:.1f}', f'one-sided conditional binomial p = {pv:.3f}'])
    table('mlip_fusion_probe.md', ['scheme', 'runs (10 ps)', 'simulated ps', 'fusion events', 'rate per ns', '95% CI per ns'], rows)

def mlip_reps(base):
    """base run + its perturbed replicas: list of (row, D_E)"""
    out = []
    for r in ML:
        if r['reverse'] or r['steps'] != 5000: continue
        if r['name'] == base or (r['name'].startswith(base + '__p') ):
            out.append((r, de_trunc('mlip', r, 108)))
    return out

def fig_energy_walk():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    rows = []
    for ax, system, nat, sel, tu in [
        (axes[0], 'lj', 256, [('grid__f64__f64__native__s1__n10000', 'float64'), ('grid__f32__f32__native__s1__n10000', 'float32 everywhere'),
                              ('grid__f64__fp16__quire__s1__n10000', 'float16 + quire'), ('grid__f64__p16e2__native__s1__n10000', 'posit16 es2 native'),
                              ('grid__f64__p16e2__quire__s1__n10000', 'posit16 es2 + quire'), ('grid__f64__p16e1__quire__s1__n10000', 'posit16 es1 + quire'),
                              ('long__fix64__p16e2__quire__s1__n50000', 'posit16 es2 + quire, fixed64 pos, 250 τ'),
                              ('long__f32__f32__native__s1__n50000', 'float32 everywhere, 250 τ')], 'τ'),
        (axes[1], 'mlip', 108, [('grid__f64__f64__native__n5000', 'float64'), ('grid__f64__f32__native__n5000', 'float32'),
                                ('grid__f64__p16e2__quire__n5000', 'posit16 es2 + quire'), ('grid__f64__p16e1__quire__n5000', 'posit16 es1 + quire'),
                                ('grid__f64__nn-int8__exact__n5000', 'int8 network'), ('grid__f64__nn-p8e1s__exact__n5000', 'scaled posit8 es1 network + quire'),
                                ('long__fix64__p16e2__quire__n15000', 'posit16 es2 + quire, fixed64 pos, 30 ps')], 'ps')]:
        for name, lab in sel:
            s_ = series(system, name)
            if s_ is None: continue
            L, rms, alpha, DE = energy_walk(s_['t'], s_['E'], nat)
            comp = 'f64' if 'f64__f64' in name else ('f32' if 'f32' in name else ('fp16' if 'fp16' in name else ('p16e1' if 'p16e1' in name else ('p16e2' if 'p16e2' in name else None))))
            col = FMT_COLOR.get(comp, C['yellow'] if 'int8' in name else C['red'])
            ax.plot(L, rms, color=col, lw=1.4, ls=(0, (1, 1.2)) if 'native' in name and comp not in ('f64', 'f32') else ('-' if 'long' not in name else (0, (4, 1.5))), label=f'{lab}  (α = {alpha:.2f})')
            rows.append([system, lab, f'{alpha:.2f}', fmt_e(DE, 2)])
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel(f'lag ({tu})'); ax.legend(fontsize=6)
    axes[0].set_ylabel('RMS energy change per atom (ε)'); axes[0].set_title('LJ: energy random walk vs drift')
    axes[1].set_ylabel('RMS energy change per atom (eV)'); axes[1].set_title('Cu MLIP: energy random walk vs drift')
    save(fig, 'fig12_energy_walk.png')
    table('energy_walk.md', ['system', 'configuration', 'α (ΔE_rms ∝ lag^α)', 'D_E = ⟨ΔE²⟩/2t per atom'], rows)

def hw_table():
    if not HW: return
    order = [('fp32', 'IEEE float32'), ('bf16', 'bfloat16'), ('fp16', 'IEEE float16'), ('fp8_e4m3', 'FP8 E4M3 (IEEE-style)'),
             ('posit32_2', 'posit<32,2>'), ('posit16_2', 'posit<16,2>'), ('posit16_1', 'posit<16,1>'), ('posit8_2', 'posit<8,2>'),
             ('posit8_0', 'posit<8,0>'), ('int8', 'int8'), ('mxint8', 'MXINT8'), ('mxfp8_e4m3', 'MXFP8 E4M3')]
    rows = []
    for key, lab in order:
        get = lambda u: hw_cost(key, u)
        cell = lambda u: (f"{float(get(u)['nand2_eq']):.0f} / {int(float(get(u)['luts']))}" if get(u) else '-')
        rows.append([lab, cell('add'), cell('mul'), cell('mac'), cell('fma'), cell('quire_mac') if 'posit' in key else cell('kulisch_mac'),
                     cell('quire_to_posit'), cell('mac_per_element') if 'mx' in key else '-'])
    table('hw_summary.md', ['format', 'add', 'mul', 'MAC (2 roundings)', 'FMA', 'quire/Kulisch MAC', 'quire→posit', 'MX per element'], rows)

if __name__ == '__main__':
    for f in [fig_lj_traces, fig_lj_heatmap, fig_h2, fig_force, fig_rev, fig_obs, fig_h3, fig_long, fig_pareto, tables, hw_table, fig_h1h2_replicas, fig_energy_walk, fig_fusion, fig_fusion_probe]:
        try: f()
        except Exception as e: print('FIGURE FAILED', f.__name__, repr(e))
