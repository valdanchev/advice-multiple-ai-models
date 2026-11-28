# Analysis code as run on the study data: "Advice from multiple AI models reduces overreliance only when their errors diverge"

Code for the analyses of Studies 1–2 (N = 441) reported in the manuscript. All scripts run from the folder that contains `stimuli/` and `analysis/`.

## Inputs not included
- `in_raw/a.csv`, `in_raw/b.csv`: Qualtrics exports (conditions C1/T1/T2 and C2). Under the consent participants gave,
  individual-level data cannot be shared publicly, so these files are not included. Anonymised copies (Prolific and
  Qualtrics identifiers, IP addresses and locations removed; participant codes P001–P441) are available to qualified
  researchers on request (see the top-level README). Steps 0–2 need them; every later step can be checked from the
  files in `outputs_study_data/`.
- `in_survey/raw_clean.txt`: text print-out of the survey, used once to recover the advice participants saw (the survey print-outs are in `../materials/survey/`).
- `src/MMLU-Pro/eval_results/`: model outputs released by TIGER-Lab (https://github.com/TIGER-AI-Lab/MMLU-Pro),
  files `model_outputs_gpt-4o-2024-08-06_5shots.zip`, `model_outputs_claude-3-5-sonnet-20241022_5shots.json.zip`,
  `model_outputs_Meta-Llama-3_1-70B_5shots.zip`.

Included stimuli: `stimuli/hits.json` (the 32 MMLU-Pro questions) and `stimuli/advice_final.json` (the answer each model
showed, after manual checks against the survey print-out).

## Run order
| Step | Script | Does | Writes |
|---|---|---|---|
| 0 | `stimuli/parse_advice.py` | parses the advice shown from the survey print-out (manually checked into `advice_final.json`) | `stimuli/advice.json` |
| 1 | `analysis/build_trials.py` | trial-level and participant-level data from the two Qualtrics exports | `trials_raw.csv`, `participants.csv` |
| 2 | `analysis/derive.py` | derived variables; model accuracies, pattern frequencies and the chance-corrected share of matching wrong answers from the full MMLU-Pro outputs; Bayesian benchmark at ρ = 0.35 with each model's own signal at its overall accuracy | `d.csv`, `dm.csv`, `params.json` |
| 3 | `analysis/models.R` | confirmatory and exploratory GLMMs (M1, M2, M5–M7, and M3–M4 with one outcome per model, used for the per-model checks; the reported M3 and M4 are step 17) | `models_out.txt`, `results_main.rds` |
| 4 | `analysis/robust.R` | robustness checks, decision time (M8), moderators (M9) | `robust_out.txt`, `results_robust.rds` |
| 5 | `analysis/m9.R` | re-run of the M9 moderator models | `m9_out.txt` |
| 6 | `analysis/baserates.R` | results reweighted to the models' natural agreement patterns | `baserates_out.txt` |
| 7 | `analysis/bench_policy.py` | pattern frequencies in the question bank and benchmark summaries at ρ = 0.35 (used by steps 26 and 27) | `bench_policy.json` |
| 8 | `analysis/fig1.py` | Fig 1 | `analysis/figs/fig1_design.png` |
| 9 | `analysis/additional_analyses.R` | additional analyses: net gain in accuracy, decision-level overreliance, demographic moderators, stimulus correlations, private knowledge and confidence | `additional_analyses_out.txt` |
| 10 | `analysis/benchmark_confidence.py` | benchmark with a confidence-informed prior, at the calibrated ρ (run after step 23) | `benchmark_confidence_out.txt` |
| 11 | `analysis/error_correlation.py` | error correlation on the full question bank: co-failure by model pair, shared wrong answers and the chance-corrected share of matching wrong answers | `error_correlation_out.txt` |
| 12 | `analysis/prereg_tests.py` | preregistered tests (H1: C1 vs T1; H2: T1 vs T2) and the added Study 2 comparison (C2 vs T2) on overreliance and final accuracy; net gain; equal-weight sensitivity; condition balance; participant-cluster bootstrap of matched adoption. Runs on the anonymised replication data | `prereg_tests_out.txt` |
| 13 | `analysis/e2_trial_cluster.R` | matched adoption model with a random intercept for each decision | `e2_trial_cluster_out.txt` |
| 14 | `analysis/fit_diagnostics.R` | singularity and convergence of every reported GLMM | `fit_diagnostics_out.txt` |
| 15 | `analysis/si_logodds.R` | condition effects as odds ratios, alongside the probability differences (SI Appendix, S5) | `si_logodds_out.txt` |
| 16 | `analysis/matched_prep.py` | one outcome per decision and distinct wrong answer; flags the 17 wrong answers shown alone | `dm_dedup.csv`, `matched_prep_out.txt` |
| 17 | `analysis/matched_models.R` | M3 (the 17 wrong answers shown alone, and all wrong answers) and M4, with one outcome per decision | `matched_models_out.txt` |
| 18 | `analysis/matched_robust.R` | robustness of M3: excluding ambiguous keys, mathematics, and the fastest 5% | `matched_robust_out.txt` |
| 19 | `analysis/matched_boot.py` | adoption of each of the 17 wrong answers; participant and question bootstraps; permutation test by whether another model repeated the answer | `matched_boot.json` |
| 20 | `analysis/m1_weights.R` | M1 contrast with equal and with observed weights over initial correctness | `m1_weights_out.txt` |
| 21 | `analysis/subject_moderation.R` | whether the effect of three models on final accuracy differs across the four subjects | `subject_moderation_out.txt` |
| 22 | `analysis/arm_diffs.py` | differences between conditions in participant-level outcomes. Runs on the anonymised replication data | `arm_diffs.json` |
| 23 | `analysis/rho_calibrate.py` | ρ calibrated so that the shared-signal model reproduces the observed share of matching wrong answers | `rho_calibrate.json` |
| 24 | `analysis/benchmark.py` | Bayesian benchmark at the calibrated ρ with each model's overall accuracy held at its observed value, and sensitivity settings (uses `benchmark_model.py`) | `benchmark.csv`, `benchmark.json` |
| 25 | `analysis/bench_qrange.py` | benchmark adoption of a lone and a repeated wrong answer across priors from 0.17 to 0.70 | `bench_qrange.json` |
| 26 | `analysis/deploy.py` | deployment simulation: single vendors, all three, majority and Bayes-optimal, under the question bank's patterns and under ρ = 0.37, 0 and 0.5 | `deploy.json` |
| 27 | `analysis/reweighting.py` | final accuracy reweighted to the question bank's patterns | `reweighting.json` |
| 28 | `analysis/si_extra.py` | decision-level adoption by pattern, reweighted adoption, benchmark excess with intervals, private knowledge | `si_extra.json` |
| 29 | `analysis/si_tables.R` | full fixed- and random-effects tables of the mixed models (SI Appendix, S5) | `si_tables_out.txt`, `si_tables.json` |
| 30 | `analysis/figures.py` | Figs 2–5 | `analysis/figs/*.png` |

`dm_dedup.csv` and `benchmark.csv` are trial-level files and, like `d.csv` and `dm.csv`, are not included.
`deploy.py` reads the public MMLU-Pro outputs from `../simulated/materials/mmlu_pro_model_outputs_4subjects.csv`.

Preregistration (https://osf.io/nrmke) labels map to the manuscript as prereg C2 → C1, T2 → T1, T4 → T2; the
manuscript's C2 (one model with reasoning) was added after the preregistration.

Example: `python3 -I analysis/derive.py`, `Rscript analysis/models.R > analysis/models_out.txt`,
`python3 -I analysis/prereg_tests.py <replication_package/data>`, `python3 -I analysis/arm_diffs.py <replication_package/data>`.

## Software
R 4.3.3 with lme4 1.1-35.1 (optimizer bobyqa), emmeans 1.10.0, sandwich 3.1-0, lmtest 0.9-40, jsonlite.
Python 3 with pandas 2.x, numpy, scipy, matplotlib.

## Outputs included
`outputs_study_data/` holds the console output or JSON results of each step, `params.json` (model accuracies, priors,
pattern frequencies) and the figures, so results can be checked without the raw data.
These outputs come from the study data. To run the same scripts end to end without the study data, use
`../simulated/`.
