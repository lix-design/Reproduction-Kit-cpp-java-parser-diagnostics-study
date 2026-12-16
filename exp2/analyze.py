import json, re, statistics as st, itertools, random, collections
import numpy as np
from scipy.stats import mannwhitneyu

R = json.load(open('results.json'))
TOOLS = ['clang++', 'g++', 'javac']
OPS = ['semicolon', 'open_brace', 'close_brace', 'open_paren', 'close_paren', 'open_bracket', 'close_bracket']
S = [r for r in R if r['kind'] == 'single']
D = [r for r in R if r['kind'] == 'double']

def total(r): return len(r['diags'])
def hit(r, tol=1):
    if not r['diags']: return False
    first = min(r['diags'], key=lambda d: 0)  # first in output order
    return abs(r['diags'][0][0] - r['fault_lines'][0]) <= tol
def dist(r):
    return abs(r['diags'][0][0] - r['fault_lines'][0]) if r['diags'] else None

def boot_ci(x, n=2000, seed=1):
    rng = np.random.default_rng(seed); x = np.array(x, float)
    m = [rng.choice(x, len(x), replace=True).mean() for _ in range(n)]
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))

def cliffs(a, b):
    a = np.array(a); b = np.array(b)
    gt = sum((x > b).sum() for x in a); lt = sum((x < b).sum() for x in a)
    return (gt - lt) / (len(a) * len(b))

out = {}
print('=== SINGLE-FAULT: overall per tool (mutants that were rejected by the compiler)')
rej = {t: [r for r in S if r['tool'] == t and r['diags']] for t in TOOLS}
acc = {t: [r for r in S if r['tool'] == t and not r['diags']] for t in TOOLS}
for t in TOOLS:
    tot = [total(r) for r in rej[t]]
    exc = [x - 1 for x in tot]
    lo, hi = boot_ci(tot)
    h = sum(hit(r) for r in rej[t]) / len(rej[t])
    ds = [dist(r) for r in rej[t]]
    print(f'{t:8s} n_mut={len(rej[t])+len(acc[t])} accepted={len(acc[t])} rejected={len(rej[t])} '
          f'mean_diag={np.mean(tot):.2f} [{lo:.2f},{hi:.2f}] median={np.median(tot):.0f} max={max(tot)} '
          f'pct_exactly1={100*np.mean([x==1 for x in tot]):.1f} mean_cascade={np.mean(exc):.2f} '
          f'loc_hit(<=1line)={100*h:.1f}% mean_dist={np.mean(ds):.2f} median_dist={np.median(ds):.0f}')
    out[t] = dict(n=len(rej[t])+len(acc[t]), accepted=len(acc[t]), mean=float(np.mean(tot)), ci=[lo, hi],
                  median=float(np.median(tot)), max=max(tot), pct1=100*float(np.mean([x == 1 for x in tot])),
                  cascade=float(np.mean(exc)), hit=100*h, dist=float(np.mean(ds)))

print('\n=== Mann-Whitney U on total diagnostics (rejected mutants), Bonferroni x3')
for a, b in itertools.combinations(TOOLS, 2):
    xa = [total(r) for r in rej[a]]; xb = [total(r) for r in rej[b]]
    u, p = mannwhitneyu(xa, xb, alternative='two-sided')
    print(f'{a} vs {b}: U={u:.0f} p={p:.3g} p_bonf={min(1,p*3):.3g} cliffs_delta={cliffs(xa, xb):+.3f}')
    out[f'mw_{a}_{b}'] = dict(U=float(u), p=float(p), delta=cliffs(xa, xb))

print('\n=== per fault type: mean total diagnostics / %exactly one / accepted')
tab = {}
for op in OPS:
    row = []
    for t in TOOLS:
        xs = [r for r in S if r['tool'] == t and r['op'] == op]
        rj = [total(r) for r in xs if r['diags']]
        ac = sum(1 for r in xs if not r['diags'])
        row.append((len(xs), ac, np.mean(rj) if rj else float('nan'), 100*np.mean([x == 1 for x in rj]) if rj else float('nan')))
        tab[(op, t)] = row[-1]
    print(f'{op:13s} ' + ' | '.join(f'{t}: n={n} acc={a} mean={m:.2f} one={o:.0f}%' for t, (n, a, m, o) in zip(TOOLS, row)))
json.dump({f'{k[0]}|{k[1]}': v for k, v in tab.items()}, open('per_op.json', 'w'))

print('\n=== per program mean total diagnostics')
for p in ['P1', 'P2', 'P3']:
    print(p, ' | '.join(f"{t}: {np.mean([total(r) for r in rej[t] if r['prog']==p]):.2f}" for t in TOOLS))

print('\n=== most frequent normalised cascade messages (diagnostics after the first), single-fault')
def norm(m):
    m = re.sub(r"[‘’'`\"“”][^‘’'`\"“”]*[‘’'`\"“”]", 'X', m)
    m = re.sub(r'\d+', 'N', m)
    return m.strip()
for t in TOOLS:
    c = collections.Counter()
    for r in rej[t]:
        for (_, msg) in r['diags'][1:]:
            c[norm(msg)] += 1
    print(f'--- {t}: total cascade diags={sum(c.values())}')
    for m, k in c.most_common(6): print(f'   {k:4d}  {m}')

print('\n=== DOUBLE-FAULT')
for t in TOOLS:
    xs = [r for r in D if r['tool'] == t and r['diags']]
    tot = [total(r) for r in xs]
    both = []; cov_counts = []
    for r in xs:
        c = sum(any(abs(d[0] - fl) <= 1 for d in r['diags']) for fl in r['fault_lines'])
        cov_counts.append(c); both.append(c == 2)
    print(f'{t:8s} n={len(xs)} mean_diag={np.mean(tot):.2f} median={np.median(tot):.0f} both_faults_reported={100*np.mean(both):.1f}% mean_faults_reported={np.mean(cov_counts):.2f}')
    out['double_'+t] = dict(n=len(xs), mean=float(np.mean(tot)), both=100*float(np.mean(both)), cov=float(np.mean(cov_counts)))
for a, b in itertools.combinations(TOOLS, 2):
    xa = [total(r) for r in D if r['tool'] == a and r['diags']]; xb = [total(r) for r in D if r['tool'] == b and r['diags']]
    u, p = mannwhitneyu(xa, xb, alternative='two-sided')
    print(f'double {a} vs {b}: p={p:.3g} p_bonf={min(1,p*3):.3g} delta={cliffs(xa, xb):+.3f}')
json.dump(out, open('summary.json', 'w'), indent=1)

# ---- figure: mean diagnostics per fault type
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(6.4, 2.9), dpi=200)
w = 0.26; x = np.arange(len(OPS))
labels = ['missing ;', 'missing {', 'missing }', 'missing (', 'missing )', 'missing [', 'missing ]']
cols = {'clang++': '#4c72b0', 'g++': '#dd8452', 'javac': '#55a868'}
for i, t in enumerate(TOOLS):
    ax.bar(x + (i - 1) * w, [tab[(op, t)][2] for op in OPS], w, label={'clang++': 'Clang', 'g++': 'G++', 'javac': 'javac'}[t], color=cols[t])
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=7); ax.set_ylabel('Mean diagnostics per fault', fontsize=8)
ax.tick_params(axis='y', labelsize=7); ax.legend(fontsize=7, frameon=False); ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout(); plt.savefig('fig_mean_diag.png')
print('figure saved')
