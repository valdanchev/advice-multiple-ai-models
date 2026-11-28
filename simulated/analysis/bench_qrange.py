"""Benchmark adoption of a shared wrong answer and of a lone wrong answer across a wide range of prior accuracy q
(user competence), at the calibrated rho and at rho = 0.5, with each model's overall accuracy held at its observed value."""
import json, numpy as np, pandas as pd
import importlib.util
_s = importlib.util.spec_from_file_location("benchmark_model", "analysis/benchmark_model.py"); BM = importlib.util.module_from_spec(_s); _s.loader.exec_module(BM)
d = pd.read_csv("intermediate/d.csv", dtype={"item": str}); params = json.load(open("outputs/params.json"))
H = {str(r["question_id"]): r for r in json.load(open("materials/hits.json"))}; M = ("ChatGPT", "Claude", "Llama")
u = pd.read_csv("intermediate/dm_dedup.csv", dtype={"item": str}); RC = json.load(open("outputs/rho_calibrate.json"))["rho_calibrated"]
keep = u[u.others.isin(["alone", "one correct, one agrees", "one correct, one different"])][["pid", "item", "ans_m", "others"]]
dd = d.merge(keep, on=["pid", "item"]); res = {}
for q in [0.17, 0.3, 0.4, 0.5, 0.6, 0.7]:
    Q = {s: q for s in params["q"]}
    for rho in [RC, 0.5]:
        of = dd.apply(lambda r: BM.bench(r, rho, 0, H, params, Q)[1], axis=1)
        res[f"q={q}, rho={rho}"] = (dd.assign(a=(of == dd.ans_m).astype(int)).groupby("others").a.mean().round(3)).to_dict()
json.dump(res, open("outputs/bench_qrange.json", "w"), indent=1); [print(k, v) for k, v in res.items()]
