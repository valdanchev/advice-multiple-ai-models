"""Item-level matched adoption and cluster-bootstrap intervals (participants; questions)."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import pandas as pd, numpy as np, json, itertools
u = pd.read_csv(f'{WORK}/dm_dedup.csv', dtype={'item': str}); s = u[u.matched == 1].copy()
I = pd.read_csv(f'{WORK}/d.csv', dtype={'item': str}).groupby('item')[['subject', 'ambiguous_key']].first()
rep = {'one correct, one agrees': 'repeated', 'both wrong, one agrees': 'repeated'}
t = s.groupby(['pair', 'n_llm']).adopt_m.agg(['mean', 'size']).unstack()
t.columns = ['alone', 'three', 'n_alone', 'n_three']
oth = s[s.n_llm == 3].groupby('pair').others.agg(lambda x: x.mode()[0]); t['others'] = oth
t['repeated'] = t.others.map(lambda o: o in rep); t['change'] = t.three - t.alone
t['item'] = [p.split(':')[0] for p in t.index]; t['subject'] = [I.loc[i, 'subject'] for i in t.item]
t['ambiguous'] = [I.loc[i, 'ambiguous_key'] == 1 for i in t.item]
t = t.sort_values(['repeated', 'change'])
out = {'item_table': t.round(3).reset_index().to_dict(orient='records')}
print(t.round(2).to_string())
rng = np.random.default_rng(2026)
def rawdiff(x): return x[x.n_llm == 3].adopt_m.mean() - x[x.n_llm == 1].adopt_m.mean()
# participant-cluster bootstrap (participants resampled within arm)
P = {k: g for k, g in s.groupby('pid')}; arm = s.groupby('pid').n_llm.first()
B = []
for _ in range(2000):
    ids = np.concatenate([rng.choice(arm[arm == a].index.values, (arm == a).sum()) for a in (1, 3)])
    B.append(rawdiff(pd.concat([P[i] for i in ids])))
pt = rawdiff(s); out['strict_raw'] = {'alone': s[s.n_llm == 1].adopt_m.mean(), 'three': s[s.n_llm == 3].adopt_m.mean(), 'diff': pt,
    'ci_participant': list(np.percentile(B, [2.5, 97.5])), 'n_alone': int((s.n_llm == 1).sum()), 'n_three': int((s.n_llm == 3).sum())}
# question-cluster bootstrap over the 17 answers (pair-level means, equally weighted)
ch = t.change.values; Bi = [rng.choice(ch, len(ch)).mean() for _ in range(5000)]
out['strict_pair_mean'] = {'alone': t.alone.mean(), 'three': t.three.mean(), 'diff': ch.mean(), 'ci_question': list(np.percentile(Bi, [2.5, 97.5]))}
r, nr = t[t.repeated].change.values, t[~t.repeated].change.values
Br = [rng.choice(r, len(r)).mean() for _ in range(5000)]; Bn = [rng.choice(nr, len(nr)).mean() for _ in range(5000)]
# exact permutation test: is the change different for repeated vs non-repeated answers?
obs = r.mean() - nr.mean(); allc = t.change.values; k = len(r); cnt = 0; tot = 0
for comb in itertools.combinations(range(len(allc)), k):
    m = np.zeros(len(allc), bool); m[list(comb)] = True; tot += 1; cnt += (allc[m].mean() - allc[~m].mean()) >= obs - 1e-12
out['by_repetition'] = {'repeated_mean_change': r.mean(), 'repeated_ci_question': list(np.percentile(Br, [2.5, 97.5])), 'n_repeated': len(r),
    'not_repeated_mean_change': nr.mean(), 'not_repeated_ci_question': list(np.percentile(Bn, [2.5, 97.5])), 'n_not_repeated': len(nr),
    'perm_p_one_sided': cnt / tot, 'n_permutations': tot, 'repeated_min_max': [r.min(), r.max()], 'not_repeated_min_max': [nr.min(), nr.max()]}
ra = t[t.repeated & ~t.ambiguous].change.values
out['repeated_excluding_ambiguous'] = {'n': len(ra), 'changes': ra.round(3).tolist()}
json.dump(out, open(f'{OUT}/matched_boot.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in out.items() if k != 'item_table'}, indent=1, default=lambda x: round(float(x), 3)))
