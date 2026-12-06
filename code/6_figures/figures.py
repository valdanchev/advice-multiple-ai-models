"""Figs 2-5. Fig 2: raw rates with participant-cluster bootstrap 95% CIs. Fig 3: one outcome per decision and distinct wrong
answer (dm_dedup.csv), with the 17 wrong answers shown alone by question (matched_boot.json). Fig 4: the benchmark at the
calibrated rho (benchmark.csv). Fig 5: the deployment simulation (deploy.json)."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import os; os.makedirs(f"{OUT}/figs", exist_ok=True)
import json
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8a8a85",
                     "axes.labelcolor": "#3d3d3a", "xtick.color": "#5c5c57", "ytick.color": "#5c5c57", "axes.grid": True,
                     "grid.color": "#e6e5e0", "grid.linewidth": 0.6, "axes.axisbelow": True})
BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#8a8a85"; PCT = matplotlib.ticker.PercentFormatter(1, 0)
d = pd.read_csv(f"{WORK}/d.csv", dtype={"item": str}); dm = pd.read_csv(f"{WORK}/dm.csv", dtype={"item": str})
rng = np.random.default_rng(3)
def boot(df, col, by, B=1000):
    pm = df.groupby(["pid"] + by)[col].agg(["sum", "count"]).reset_index(); res = {}
    for k, g in pm.groupby(by):
        est = g["sum"].sum() / g["count"].sum(); idx = rng.integers(0, len(g), (B, len(g)))
        bs = g["sum"].values[idx].sum(1) / g["count"].values[idx].sum(1); res[k if isinstance(k, tuple) else (k,)] = (est, *np.quantile(bs, [.025, .975]))
    return res
# Fig 2: accuracy and AI-induced errors
d["harm_ev"] = ((d.init_correct == 1) & (d.final_correct == 0)).astype(int)
fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
for a, col, title in ((ax[0], "final_correct", "Final accuracy"), (ax[1], "harm_ev", "AI-induced errors\n(correct answer switched to wrong)")):
    r = boot(d, col, ["exp", "n_llm"])
    for j, (n, c, lab) in enumerate(((1, GRAY, "One model"), (3, BLUE, "Three models"))):
        xs = np.array([0, 1]) + (j - .5) * 0.28
        est = [r[(e, n)][0] for e in (1, 2)]; lo = [r[(e, n)][1] for e in (1, 2)]; hi = [r[(e, n)][2] for e in (1, 2)]
        a.bar(xs, est, 0.26, color=c, label=lab, zorder=2)
        a.errorbar(xs, est, yerr=[np.subtract(est, lo), np.subtract(hi, est)], fmt="none", ecolor="#3d3d3a", lw=1, capsize=3, zorder=3)
        top = a.get_ylim()[1] if False else (0.65 if col == "final_correct" else 0.065)
        for x, v, h in zip(xs, est, hi): a.text(x, h + top * 0.015, f"{v:.0%}" if col == "final_correct" else f"{v:.1%}", ha="center", va="bottom", fontsize=8, color="#3d3d3a")
    a.set_xticks([0, 1], ["Answers only\n(Study 1)", "With reasoning\n(Study 2)"]); a.set_title(title, fontsize=10, loc="left")
    a.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0))
fig.legend(*ax[0].get_legend_handles_labels(), frameon=False, loc="upper right", ncol=2, fontsize=8); ax[0].set_ylim(0, .65); ax[1].set_ylim(0, .065)
fig.tight_layout(rect=(0, 0, 1, .93)); fig.savefig(f"{OUT}/figs/fig2_accuracy_harm.png", dpi=200)
# Figs 3-5
u = pd.read_csv(f"{WORK}/dm_dedup.csv", dtype={"item": str}); rng = np.random.default_rng(3)
order = ["alone", "both correct", "one correct, one different", "one correct, one agrees", "both wrong, none agree", "both wrong, one agrees"]
labels = ["Shown alone\n(one model)", "Both others\ncorrect", "One correct,\none different", "One correct,\none agrees", "Both wrong,\nneither agrees", "Both wrong,\none agrees"]
# Fig 3
o = {k[0]: v for k, v in boot(u, "adopt_m", ["others"]).items()}
fig, (a, b) = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw={"width_ratios": [2.1, 1]}); xs = np.arange(len(order))
cols = [GRAY] + [ORANGE if "agrees" in k else BLUE for k in order[1:]]; est = [o[k][0] for k in order]
a.bar(xs, est, 0.6, color=cols, zorder=2)
a.errorbar(xs, est, yerr=[[o[k][0] - o[k][1] for k in order], [o[k][2] - o[k][0] for k in order]], fmt="none", ecolor="#3d3d3a", lw=1, capsize=3, zorder=3)
for x, v, k in zip(xs, est, order): a.text(x, o[k][2] + 0.015, f"{v:.0%}", ha="center", fontsize=8.5, color="#3d3d3a")
a.axhline(o["alone"][0], ls="--", lw=1, color=GRAY, zorder=1); a.set_xticks(xs, labels, fontsize=8); a.yaxis.set_major_formatter(PCT); a.set_ylim(0, 1)
a.set_title("A  Adoption of a model's wrong answer, by what the other two models said", fontsize=10, loc="left")
t = pd.DataFrame(json.load(open(f"{OUT}/matched_boot.json"))["item_table"])
for r in t.itertuples():
    c = ORANGE if r.repeated else BLUE
    b.plot([0, 1], [r.alone, r.three], color=c, lw=1.2, alpha=.85, marker="o", ms=3.5, zorder=3)
b.set_xticks([0, 1], ["Shown alone", "With two\nother models"], fontsize=8.5); b.set_xlim(-.25, 1.25); b.set_ylim(0, 1); b.yaxis.set_major_formatter(PCT)
b.set_title("B  The same wrong answer, by question", fontsize=10, loc="left")
b.text(0.5, .97, "another model repeated it (6 answers)", color=ORANGE, fontsize=7.5, ha="center"); b.text(0.5, .91, "not repeated (11 answers)", color=BLUE, fontsize=7.5, ha="center")
fig.tight_layout(); fig.savefig(f"{OUT}/figs/fig3_adoption_by_others.png", dpi=200)
# Fig 4
bc = pd.read_csv(f"{WORK}/benchmark.csv", dtype={"item": str}); RC = json.load(open(f"{OUT}/rho_calibrate.json"))["rho_calibrated"]
v = u.merge(bc[["pid", "item", "opt_final_cal"]], on=["pid", "item"]); v["opt"] = (v.opt_final_cal == v.ans_m).astype(int)
ex = v.groupby("others")[["adopt_m", "opt"]].mean().loc[order]
fig, a = plt.subplots(figsize=(8, 3.4))
a.bar(xs - .17, ex.adopt_m, .32, color=BLUE, label="Observed", zorder=2); a.bar(xs + .17, ex.opt, .32, color="#b7d3f6", label=f"Bayes-optimal (ρ = {RC:.2f})", zorder=2)
a.set_xticks(xs, labels, fontsize=8.5); a.yaxis.set_major_formatter(PCT); a.set_ylim(0, 1.08); a.legend(frameon=False, fontsize=8, loc="upper center", ncol=2)
a.set_title("Observed vs Bayes-optimal adoption of a model's wrong answer", fontsize=10, loc="left")
fig.tight_layout(); fig.savefig(f"{OUT}/figs/fig4_benchmark.png", dpi=200)
# Fig 5
D = json.load(open(f"{OUT}/deploy.json"))["results"]; sc = list(D); scl = ["Question bank\n(observed patterns)", f"ρ = {RC:.2f}\n(estimated)", "ρ = 0\n(independent)", "ρ = 0.5\n(heavily shared)"]
pols = ["random vendor", "Claude 3.5 Sonnet only", "show all three", "majority only", "Bayes-optimal"]
pl = ["Random single\nvendor", "Best single\nvendor", "Show all\nthree", "Majority\nonly*", "Bayes-\noptimal*"]
cs = ["#c9c8c2", "#8a8a85", BLUE, "#86b6ef", "#184f95"]
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.8))
for a, met, ci, ttl in ((ax[0], "correct_per_100", "correct_ci", "A  Correct decisions per 100"), (ax[1], "ai_errors_per_100", "ai_errors_ci", "B  AI-induced errors per 100")):
    for j, (p, c, lab) in enumerate(zip(pols, cs, pl)):
        xx = np.arange(len(sc)) + (j - 2) * .16; val = [D[s][p][met] for s in sc]
        lo = [D[s][p][met] - D[s][p][ci][0] for s in sc]; hi = [D[s][p][ci][1] - D[s][p][met] for s in sc]
        a.bar(xx, val, .15, color=c, label=lab.replace("-\n", "").replace("\n", " "), zorder=2); a.errorbar(xx, val, yerr=[lo, hi], fmt="none", ecolor="#3d3d3a", lw=.8, capsize=1.5, zorder=3)
    a.set_xticks(np.arange(len(sc)), scl, fontsize=8); a.set_title(ttl, fontsize=10, loc="left")
ax[0].set_ylim(40, 85); ax[1].set_ylim(0, 4.5); ax[0].legend(frameon=False, fontsize=7, loc="upper left", ncol=3)
fig.text(0.01, 0.01, "Best single vendor = Claude 3.5 Sonnet. *Model-based predictions; the other displays use observed behaviour. Error bars: 95% bootstrap intervals.", fontsize=7, color="#5c5c57")
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(f"{OUT}/figs/fig5_policies.png", dpi=200)
print(ex.round(3)); print({k: [round(x, 3) for x in v] for k, v in o.items()})
