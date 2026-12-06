"""Benchmark adoption of a shared wrong answer and of a lone wrong answer across a wide range of prior accuracy q
(user competence), at the calibrated rho and at rho = 0.5, with each model's overall accuracy held at its observed value."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import json, numpy as np, pandas as pd
import importlib.util
_s = importlib.util.spec_from_file_location("benchmark_model", f"{CODE}/5_benchmark_and_simulation/benchmark_model.py"); BM = importlib.util.module_from_spec(_s); _s.loader.exec_module(BM)
d = pd.read_csv(f"{WORK}/d.csv", dtype={"item": str}); params = json.load(open(f"{OUT}/params.json"))
H = {str(r["question_id"]): r for r in json.load(open(f"{MAT}/hits.json"))}; M = ("ChatGPT", "Claude", "Llama")
u = pd.read_csv(f"{WORK}/dm_dedup.csv", dtype={"item": str}); RC = json.load(open(f"{OUT}/rho_calibrate.json"))["rho_calibrated"]
keep = u[u.others.isin(["alone", "one correct, one agrees", "one correct, one different"])][["pid", "item", "ans_m", "others"]]
dd = d.merge(keep, on=["pid", "item"]); res = {}
for q in [0.17, 0.3, 0.4, 0.5, 0.6, 0.7]:
    Q = {s: q for s in params["q"]}
    for rho in [RC, 0.5]:
        of = dd.apply(lambda r: BM.bench(r, rho, 0, H, params, Q)[1], axis=1)
        res[f"q={q}, rho={rho}"] = (dd.assign(a=(of == dd.ans_m).astype(int)).groupby("others").a.mean().round(3)).to_dict()
json.dump(res, open(f"{OUT}/bench_qrange.json", "w"), indent=1); [print(k, v) for k, v in res.items()]
