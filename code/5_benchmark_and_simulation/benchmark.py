"""Bayesian benchmark at the calibrated rho (rho_calibrate.json), with each model's overall accuracy held at its observed
value (benchmark_model.py), and sensitivity settings: prior shifted by -0.05 and +0.05, rho = 0 and rho = 0.5.
Writes work/<data>/benchmark.csv (trial-level decisions) and outputs/benchmark.json (summaries)."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import json, numpy as np, pandas as pd
import importlib.util
_s = importlib.util.spec_from_file_location("benchmark_model", f"{CODE}/5_benchmark_and_simulation/benchmark_model.py"); BM = importlib.util.module_from_spec(_s); _s.loader.exec_module(BM)
d = pd.read_csv(f"{WORK}/d.csv", dtype={"item": str}); params = json.load(open(f"{OUT}/params.json"))
H = {str(r["question_id"]): r for r in json.load(open(f"{MAT}/hits.json"))}; M = ("ChatGPT", "Claude", "Llama"); Q = params["q"]
RC = json.load(open(f"{OUT}/rho_calibrate.json"))["rho_calibrated"]
for tag, rho, qs in (("_cal", RC, 0), ("_cal_qlo", RC, -0.05), ("_cal_qhi", RC, 0.05), ("_adj0", 0.0, 0), ("_adj05", 0.5, 0)):
    out = d.apply(lambda r: BM.bench(r, rho, qs, H, params, Q), axis=1, result_type="expand")
    d["opt_switch" + tag], d["opt_final" + tag] = out[0], out[1]
d[["pid", "item"] + [c for c in d.columns if c.endswith(("_cal", "_cal_qlo", "_cal_qhi", "_adj0", "_adj05"))]].to_csv(f"{WORK}/benchmark.csv", index=False)
u = pd.read_csv(f"{WORK}/dm_dedup.csv", dtype={"item": str}).merge(d[["pid", "item", "opt_final", "opt_final_cal", "opt_final_rho0", "opt_final_rho05", "opt_final_cal_qlo", "opt_final_cal_qhi", "opt_final_adj05", "switched", "opt_switch", "opt_switch_cal", "n_llm"]].rename(columns={"n_llm": "nl"}), on=["pid", "item"])
res = {"rho_calibrated": RC}
for c in ["opt_final", "opt_final_cal", "opt_final_rho0", "opt_final_rho05", "opt_final_adj05", "opt_final_cal_qlo", "opt_final_cal_qhi"]:
    u["a_" + c] = (u[c] == u.ans_m).astype(int)
res["adoption_by_others_decision_level"] = u.groupby("others")[["adopt_m"] + ["a_" + c for c in ["opt_final", "opt_final_cal", "opt_final_rho0", "opt_final_rho05", "opt_final_adj05", "opt_final_cal_qlo", "opt_final_cal_qhi"]]].mean().round(3).to_dict(orient="index")
res["n_by_others"] = u.groupby("others").size().to_dict()
res["switch"] = d.groupby("n_llm")[["switched", "opt_switch", "opt_switch_cal", "opt_switch_cal_qlo", "opt_switch_cal_qhi", "opt_switch_adj0", "opt_switch_adj05"]].mean().round(3).to_dict(orient="index")
d["opt_correct_cal"] = (d.opt_final_cal == d.key).astype(int)
res["opt_acc_by_config_cal"] = d[d.n_llm == 3].groupby("config").opt_correct_cal.mean().round(3).to_dict()
res["changed_decisions_vs_rho0353"] = int((d.opt_final_cal != d.opt_final).sum())
json.dump(res, open(f"{OUT}/benchmark.json", "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
