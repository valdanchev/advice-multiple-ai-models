"""Deployment simulation: each model's accuracy held at its observed value; fixed-vendor baselines, question-bank pattern
frequencies, the calibrated rho and sensitivity values, and bootstrap uncertainty (participants for behaviour; questions for the bank frequencies)."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import json, numpy as np, pandas as pd
d = pd.read_csv(f'{WORK}/d.csv', dtype={'item': str})
rc = pd.read_csv(f'{WORK}/benchmark.csv', dtype={'item': str}); d = d.merge(rc[['pid', 'item', 'opt_final_cal']], on=['pid', 'item'])
bank = pd.read_csv(f'{MAT}/mmlu_pro_model_outputs_4subjects.csv', dtype=str)
par = json.load(open(f'{OUT}/params.json')); RC = json.load(open(f'{OUT}/rho_calibrate.json'))['rho_calibrated']
CF = ["3C", "2C1W", "1C2W-agree", "1C2W-split", "0C3W-agree", "0C3W-2+1", "0C3W-split"]
MK = {'GPT-4o': 'pred_gpt4o', 'Claude 3.5 Sonnet': 'pred_claude', 'Llama 3.1 70B': 'pred_llama'}; PM = {'GPT-4o': 'ChatGPT', 'Claude 3.5 Sonnet': 'Claude', 'Llama 3.1 70B': 'Llama'}
maj_correct = {"3C": 1, "2C1W": 1, "1C2W-agree": 0, "1C2W-split": 1 / 3, "0C3W-agree": 0, "0C3W-2+1": 0, "0C3W-split": 0}
n_correct = {"3C": 3, "2C1W": 2, "1C2W-agree": 1, "1C2W-split": 1, "0C3W-agree": 0, "0C3W-2+1": 0, "0C3W-split": 0}
def pattern(k, preds):
    w = [x for x in preds if x != k]
    if not w: return "3C"
    if len(w) == 1: return "2C1W"
    if len(w) == 2: return "1C2W-agree" if w[0] == w[1] else "1C2W-split"
    return {1: "0C3W-agree", 2: "0C3W-2+1", 3: "0C3W-split"}[len(set(w))]
bank['pattern'] = [pattern(r.key, [r.pred_gpt4o, r.pred_claude, r.pred_llama]) for r in bank.itertuples()]
for m, c in MK.items(): bank['ok_' + m] = (bank[c] == bank.key).astype(int)
def bank_inputs(b):            # frequencies and per-model accuracy, averaged over the four subjects (as in the paper)
    g = b.groupby('subject'); f = g.pattern.value_counts(normalize=True).unstack(fill_value=0).reindex(columns=CF, fill_value=0).mean()
    acc = {m: g['ok_' + m].mean().mean() for m in MK}; return f.to_dict(), acc
def sim_inputs(rho, n=200000, seed=7):
    r = np.random.default_rng(seed); M = ["ChatGPT", "Claude", "Llama"]; tot = np.zeros(len(CF)); acc = np.zeros(3)
    for sub, ps in par["p"].items():
        p = np.array([ps[m] for m in M]); pc = p.mean()
        common = np.where(r.random(n) < pc, 0, r.integers(1, 10, n)); po = (p - rho * pc) / (1 - rho)   # own-signal accuracy keeps each model's overall accuracy fixed
        own = np.where(r.random((n, 3)) < po, 0, r.integers(1, 10, (n, 3)))
        ans = np.where(r.random((n, 3)) < rho, common[:, None], own); acc += (ans == 0).mean(0)
        k = ['K'] * n; pr = [[str(x) if x else 'K' for x in row] for row in ans]
        c = pd.Series([pattern('K', row) for row in pr]); tot += c.value_counts(normalize=True).reindex(CF, fill_value=0).values
    return dict(zip(CF, tot / 4)), dict(zip(MK, acc / 4))
def behaviour(x):
    x = x.copy(); x['harm_ev'] = ((x.init_correct == 1) & (x.final_correct == 0)).astype(int)
    C = x[x.n_llm == 1]; ok = C.single_adv == C.key; T = x[x.n_llm == 3]
    x['opt_c'] = (x.opt_final_cal == x.key).astype(int); x['opt_h'] = ((x.init_correct == 1) & (x.opt_c == 0)).astype(int); T2 = x[x.n_llm == 3]
    b = {'a_c': C[ok].final_correct.mean(), 'a_w': C[~ok].final_correct.mean(), 'h_c': C[ok].harm_ev.mean(), 'h_w': C[~ok].harm_ev.mean(),
         'acc_T': T.groupby('config').final_correct.mean().to_dict(), 'harm_T': T.groupby('config').harm_ev.mean().to_dict(),
         'acc_O': T2.groupby('config').opt_c.mean().to_dict(), 'harm_O': T2.groupby('config').opt_h.mean().to_dict()}
    for k in ('acc_T', 'harm_T', 'acc_O', 'harm_O'): b[k].setdefault('0C3W-agree', b[k]['0C3W-2+1'])   # pattern not in the design: proxy
    return b
def policies(f, acc, b):
    one = lambda pa: (pa * b['a_c'] + (1 - pa) * b['a_w'], pa * b['h_c'] + (1 - pa) * b['h_w'])
    A = {'random vendor': one(np.mean(list(acc.values())))}
    for m, a in acc.items(): A[m + ' only'] = one(a)
    A['show all three'] = (sum(f[c] * b['acc_T'][c] for c in CF), sum(f[c] * b['harm_T'][c] for c in CF))
    A['majority only'] = (sum(f[c] * (maj_correct[c] * b['a_c'] + (1 - maj_correct[c]) * b['a_w']) for c in CF), sum(f[c] * (maj_correct[c] * b['h_c'] + (1 - maj_correct[c]) * b['h_w']) for c in CF))
    A['Bayes-optimal'] = (sum(f[c] * b['acc_O'][c] for c in CF), sum(f[c] * b['harm_O'][c] for c in CF))
    return {k: (100 * v[0], 100 * v[1]) for k, v in A.items()}
scen = {'question bank (observed patterns)': bank_inputs(bank), f'rho = {RC} (calibrated)': sim_inputs(RC), 'rho = 0': sim_inputs(0.0), 'rho = 0.5': sim_inputs(0.5)}
B0 = behaviour(d); point = {s: policies(f, a, B0) for s, (f, a) in scen.items()}
# bootstrap: participants within arm (behaviour) x questions within subject (bank)
rng = np.random.default_rng(2027); arms = d.groupby('pid').n_llm.first(); P = {k: g for k, g in d.groupby('pid')}
draws = {s: [] for s in scen}
for bi in range(500):
    ids = np.concatenate([rng.choice(arms[arms == a].index.values, (arms == a).sum()) for a in (1, 3)])
    Bb = behaviour(pd.concat([P[i] for i in ids]))
    bb = pd.concat([g.sample(len(g), replace=True, random_state=int(rng.integers(1e9))) for _, g in bank.groupby('subject')])
    for s, (f, a) in scen.items():
        if s.startswith('question bank'): f, a = bank_inputs(bb)
        draws[s].append(policies(f, a, Bb))
out = {'rho_calibrated': RC, 'inputs': {s: {'freq': {k: round(v, 3) for k, v in f.items()}, 'model_acc': {k: round(v, 3) for k, v in a.items()}} for s, (f, a) in scen.items()}, 'results': {}}
for s in scen:
    out['results'][s] = {}
    for pol in point[s]:
        acc_d = [x[pol][0] for x in draws[s]]; harm_d = [x[pol][1] for x in draws[s]]
        out['results'][s][pol] = {'correct_per_100': round(point[s][pol][0], 1), 'correct_ci': np.round(np.percentile(acc_d, [2.5, 97.5]), 1).tolist(),
                                  'ai_errors_per_100': round(point[s][pol][1], 2), 'ai_errors_ci': np.round(np.percentile(harm_d, [2.5, 97.5]), 2).tolist()}
    # difference: show all three minus best single vendor (Claude 3.5 Sonnet)
    dif = [x['show all three'][0] - x['Claude 3.5 Sonnet only'][0] for x in draws[s]]; dh = [x['show all three'][1] - x['Claude 3.5 Sonnet only'][1] for x in draws[s]]
    out['results'][s]['three minus Claude only'] = {'correct': round(point[s]['show all three'][0] - point[s]['Claude 3.5 Sonnet only'][0], 1), 'correct_ci': np.round(np.percentile(dif, [2.5, 97.5]), 1).tolist(),
                                                    'ai_errors': round(point[s]['show all three'][1] - point[s]['Claude 3.5 Sonnet only'][1], 2), 'ai_errors_ci': np.round(np.percentile(dh, [2.5, 97.5]), 2).tolist()}
json.dump(out, open(f'{OUT}/deploy.json', 'w'), indent=1, default=float)
for s, r in out['results'].items():
    print('\n==', s, out['inputs'][s]['model_acc'])
    for pol, v in r.items(): print(f"  {pol:26s}", v)
