"""Benchmark with confidence-specific priors: does a benchmark that uses participants' self-rated confidence still follow
two agreeing models? q is set to the observed initial accuracy for the participant's subject and confidence level,
instead of the subject mean. Uses the calibrated rho (rho_calibrate.json) with each model's overall accuracy held at its
observed value (benchmark_model.py); rho = 0.5 as a sensitivity check. Run after rho_calibrate.py."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import json, pandas as pd
import importlib.util
_s = importlib.util.spec_from_file_location("benchmark_model", f"{CODE}/5_benchmark_and_simulation/benchmark_model.py"); BM = importlib.util.module_from_spec(_s); _s.loader.exec_module(BM)
d = pd.read_csv(f"{WORK}/d.csv", dtype={"item": str}); params = json.load(open(f"{OUT}/params.json"))
H = {str(r["question_id"]): r for r in json.load(open(f"{MAT}/hits.json"))}; RC = json.load(open(f"{OUT}/rho_calibrate.json"))["rho_calibrated"]
QC = d.groupby(["subject", "conf_initial"]).init_correct.mean().to_dict()
def bench_conf(r, rho):
    Q = dict(params["q"]); Q[r.subject] = QC[(r.subject, r.conf_initial)]
    return BM.bench(r, rho, 0, H, params, Q)[1]
k3 = d[(d.n_llm == 3) & (d.config == "1C2W-agree")].copy()
wrong_agreed = k3.apply(lambda r: [a for a in (r.adv_ChatGPT, r.adv_Claude, r.adv_Llama) if a != r.key][0], axis=1)
k3 = k3[k3.init != wrong_agreed]
print(f"Trials with two models agreeing on a wrong answer and a correct third model (initial answer not the shared error): {len(k3)}")
for rho in (RC, 0.5):
    of = k3.apply(lambda r: bench_conf(r, rho), axis=1)
    print(f"rho = {rho}: benchmark adopting the shared wrong answer, q from subject x confidence level: {(of == wrong_agreed[k3.index]).mean():.3f}")
print("q by confidence level (pooled over subjects):"); print(d.groupby("conf_initial").init_correct.mean().round(3).to_string())
print("max q used:", round(max(QC.values()), 3))
