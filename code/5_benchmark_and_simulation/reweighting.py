"""Final accuracy reweighted to the question bank's pattern frequencies (SI Appendix, S9.1), including the pattern absent
from the design (all three models give the same wrong answer, 5.3%), given the accuracy observed when all three were
wrong and two agreed. Participant bootstrap (1,000)."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import json, numpy as np, pandas as pd
d = pd.read_csv(f'{WORK}/d.csv', dtype={'item': str})
nat = json.load(open(f'{OUT}/bench_policy.json'))['natural_freq_observed']
def rw(x, include=True):
    c = x.groupby(['n_llm', 'config']).final_correct.mean().unstack()
    c['0C3W-agree'] = c['0C3W-2+1']
    w = pd.Series(nat) if include else pd.Series(nat).drop('0C3W-agree')
    w = w / w.sum(); return {n: float((c.loc[n, w.index] * w).sum()) for n in (1, 3)}
pt_old, pt_new = rw(d, False), rw(d, True)
rng = np.random.default_rng(5); arms = d.groupby('pid').n_llm.first(); P = {k: g for k, g in d.groupby('pid')}; B = []
for _ in range(1000):
    ids = np.concatenate([rng.choice(arms[arms == a].index.values, (arms == a).sum()) for a in (1, 3)])
    B.append(rw(pd.concat([P[i] for i in ids])))
B = pd.DataFrame(B); out = {'renormalised_excluding_pattern': pt_old, 'including_pattern': pt_new,
    'ci_one': B[1].quantile([.025, .975]).tolist(), 'ci_three': B[3].quantile([.025, .975]).tolist(), 'ci_diff': (B[3] - B[1]).quantile([.025, .975]).tolist()}
json.dump(out, open(f'{OUT}/reweighting.json', 'w'), indent=1); print(json.dumps(out, indent=1))
