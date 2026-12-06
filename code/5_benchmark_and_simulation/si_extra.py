"""Additional SI numbers: decision-level pattern tables, reweighted adoption, benchmark excess with CIs,
private knowledge."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import json, numpy as np, pandas as pd
u = pd.read_csv(f'{WORK}/dm_dedup.csv', dtype={'item': str}); bc = pd.read_csv(f'{WORK}/benchmark.csv', dtype={'item': str})
nat = json.load(open(f'{OUT}/bench_policy.json'))['natural_freq_observed']
out = {}
t = u.groupby(['config', 'n_llm']).adopt_m.mean().unstack().round(3); out['adopt_by_pattern'] = t.to_dict(orient='index'); print(t)
def rw(x):
    c = x.groupby(['n_llm', 'config']).adopt_m.mean().unstack(); w = pd.Series(nat).reindex(c.columns).dropna(); w = w / w.sum()
    return {n: float((c.loc[n, w.index] * w).sum()) for n in (1, 3)}
rng = np.random.default_rng(9); arms = u.groupby('pid').n_llm.first(); P = {k: g for k, g in u.groupby('pid')}
B = []
for _ in range(1000):
    ids = np.concatenate([rng.choice(arms[arms == a].index.values, (arms == a).sum()) for a in (1, 3)]); B.append(rw(pd.concat([P[i] for i in ids])))
B = pd.DataFrame(B); out['reweighted_adoption'] = {'one': rw(u)[1], 'three': rw(u)[3], 'ci_one': B[1].quantile([.025, .975]).tolist(), 'ci_three': B[3].quantile([.025, .975]).tolist()}
v = u.merge(bc, on=['pid', 'item'])
for c in ['opt_final_cal', 'opt_final_cal_qlo', 'opt_final_cal_qhi', 'opt_final_adj0', 'opt_final_adj05']: v['o_' + c] = (v[c] == v.ans_m).astype(int)
v['ex'] = v.adopt_m - v.o_opt_final_cal
pm = v.groupby(['others', 'pid']).ex.mean().reset_index(); ci = {}
for k, g in pm.groupby('others'):
    x = g.ex.values; bs = [rng.choice(x, len(x)).mean() for _ in range(1000)]; ci[k] = [x.mean(), *np.percentile(bs, [2.5, 97.5])]
out['excess_by_others'] = ci
out['bench_cols'] = v.groupby('others')[['adopt_m', 'o_opt_final_cal', 'o_opt_final_adj0', 'o_opt_final_adj05', 'o_opt_final_cal_qlo', 'o_opt_final_cal_qhi']].mean().round(3).to_dict(orient='index')
out['n_by_others'] = v.groupby('others').size().to_dict()
a = v[v.others == 'one correct, one agrees']; out['private_knowledge'] = a.groupby('init_correct').adopt_m.agg(['mean', 'size']).to_dict(orient='index')
json.dump(out, open(f'{OUT}/si_extra.json', 'w'), indent=1, default=float); print(json.dumps({k: v for k, v in out.items() if k != 'adopt_by_pattern'}, indent=1, default=lambda x: round(float(x), 3)))
