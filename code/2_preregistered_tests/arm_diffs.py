"""Differences between arms in participant-level outcomes, with 95% CIs (Welch) and Mann-Whitney P."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import sys, numpy as np, pandas as pd, json
from scipy.stats import mannwhitneyu, t as tdist
D = sys.argv[1]                      # folder with the anonymised trials.csv (replication format)
t = pd.read_csv(f"{D}/trials.csv", dtype=str, keep_default_na=False)
t["init_c"] = (t.initial_answer == t.key).astype(int); t["final_c"] = (t.final_answer == t.key).astype(int)
def wrong_shown(r):
    w = [r.single_model_answer] if r.n_models_shown == "1" else [r.ans_gpt4o, r.ans_claude, r.ans_llama]
    return [a for a in w if a != r.key and a != "X"]
o = pd.DataFrame([(r.participant, r.condition, int(r.final_answer == a and r.kept_initial_button == "0")) for r in t.itertuples() for a in wrong_shown(r)], columns=["p", "c", "s"])
M = {"overreliance": o.groupby(["c", "p"]).s.mean(), "final_accuracy": t.groupby(["condition", "participant"]).final_c.mean(),
     "net_gain": (t.final_c - t.init_c).groupby([t.condition, t.participant]).mean()}
def welch(a, b):
    d = b.mean() - a.mean(); va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b); se = np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1)); q = tdist.ppf(.975, df)
    return {"a": a.mean(), "b": b.mean(), "diff": d, "ci": [d - q * se, d + q * se], "mw_p": mannwhitneyu(a, b).pvalue}
out = {}
for lab, a, b in [("C1_vs_T1_randomised_study1", "C1", "T1"), ("T1_vs_T2_randomised_reasoning", "T1", "T2"), ("C2_vs_T2_added", "C2", "T2"), ("C1_vs_C2_not_randomised", "C1", "C2")]:
    out[lab] = {k: welch(v[a], v[b]) for k, v in M.items()}
json.dump(out, open(f"{OUT}/arm_diffs.json", "w"), indent=1, default=float)
for k, v in out.items():
    print(k); [print("  ", o_, {kk: (np.round(vv, 3).tolist() if isinstance(vv, (list, float)) else vv) for kk, vv in r.items()}) for o_, r in v.items()]
