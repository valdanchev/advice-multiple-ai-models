"""Calibrate the common-signal parameter rho so that the model reproduces the observed chance-corrected
match rate among both-wrong model pairs (0.353), instead of setting rho equal to that rate. Each model's own-signal
accuracy is set so that its overall accuracy stays at its observed value: p_own = (p - rho * mean(p)) / (1 - rho)."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import json, numpy as np
par = json.load(open(f'{OUT}/params.json')); M = ["ChatGPT", "Claude", "Llama"]
NQ = {'business': 789, 'health_nutrition': 179, 'global_facts': 84, 'college_mathematics': 74}
TARGET = par['rho']
def implied(rho, n=1_000_000, seed=11):
    r = np.random.default_rng(seed); S = B = 0.0; allwrong = 0.0; bothwrong = 0.0
    for sub, ps in par['p'].items():
        w = NQ[sub]; p = np.array([ps[m] for m in M]); pc = p.mean()
        common = np.where(r.random(n) < pc, 0, r.integers(1, 10, n)); po = (p - rho * pc) / (1 - rho) if rho < 1 else p
        own = np.where(r.random((n, 3)) < po, 0, r.integers(1, 10, (n, 3)))
        ans = np.where(r.random((n, 3)) < rho, common[:, None], own)
        for i, j in [(0, 1), (0, 2), (1, 2)]:
            bw = (ans[:, i] != 0) & (ans[:, j] != 0); B += w * bw.mean(); S += w * (bw & (ans[:, i] == ans[:, j])).mean()
            bothwrong += w * bw.mean() / 3
        allwrong += w * (ans != 0).all(1).mean()
    s = S / B; c = 1 / 9; tot = sum(NQ.values())
    return (s - c) / (1 - c), bothwrong / tot, allwrong / tot
lo, hi = 0.2, 0.6
for _ in range(14):
    mid = (lo + hi) / 2
    if implied(mid)[0] < TARGET: lo = mid
    else: hi = mid
rho_cal = round((lo + hi) / 2, 3)
res = {"target_match_rate": TARGET, "rho_calibrated": rho_cal}
for rho in [0.0, TARGET, rho_cal, 0.5]:
    m, bw, aw = implied(rho); acc = None
    res[f"rho={rho:.3f}"] = {"implied_match_rate": round(m, 3), "pair_both_wrong": round(bw, 3), "all_three_wrong": round(aw, 3)}
json.dump(res, open(f'{OUT}/rho_calibrate.json', 'w'), indent=1); print(json.dumps(res, indent=1))
