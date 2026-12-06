# Analysis code

The same scripts run on the study data and on the simulated data. `run_all.sh` in the repository root runs them in
the order below and sets the folders they read and write:

| Folder | Set by `run_all.sh` | Holds |
|---|---|---|
| `DATA_DIR` | `data/simulated` or `data/study` | `trials_raw.csv`, `participants.csv` and `replication_format/` |
| `MAT_DIR` | `materials/stimuli` | the questions, the advice shown, the design and the MMLU-Pro model outputs |
| `WORK_DIR` | `work/simulated` or `work/study` | intermediate trial-level files and fitted models (not part of the repository) |
| `OUT_DIR` | `outputs/simulated` or `outputs/study` | console outputs, JSON results and figures (`figs/`) |

A script can also be run on its own from the repository root, for example `python3 -I code/1_data/derive.py`; without
the folder settings it uses the simulated data.

Script names are those cited in the Supplementary Information ("code: script → output").

## 1_data

| Script | Does | Writes |
|---|---|---|
| `parse_advice.py` | One-off step, not run by `run_all.sh`: parses the advice shown from the survey's text print-out; checked by hand into `materials/stimuli/advice_final.json` | `advice.json` |
| `simulate_data.py` | Simulated data only: generates a dataset with the study's design (see `data/simulated/README.md`) | `DATA_DIR/trials_raw.csv`, `participants.csv`, `replication_format/` |
| `build_trials.py` | Study data only: trial- and participant-level data from the two Qualtrics exports | `DATA_DIR/trials_raw.csv`, `participants.csv`, `build_log.txt` |
| `derive.py` | Derived variables; model accuracies, pattern frequencies and the chance-corrected share of matching wrong answers from the MMLU-Pro outputs; Bayesian benchmark at ρ = 0.35 | `WORK_DIR/d.csv`, `dm.csv`, `params.json` |

## 2_preregistered_tests

| Script | Does | Writes |
|---|---|---|
| `prereg_tests.py` | Preregistered tests (H1: C1 vs T1; H2: T1 vs T2) and the added Study 2 comparison (C2 vs T2) on overreliance and final accuracy; net gain; equal-weight sensitivity; condition balance; participant-cluster bootstrap of matched adoption | `prereg_tests_out.txt` |
| `arm_diffs.py` | Differences between conditions in participant-level outcomes | `arm_diffs.json` |

Both read the anonymised trial-level data in `DATA_DIR/replication_format/`.

## 3_mixed_models

| Script | Does | Writes |
|---|---|---|
| `models.R` | Confirmatory and exploratory logistic mixed models (M1, M2, M5–M7, and M3–M4 with one outcome per model, used for the per-model checks; the reported M3 and M4 are in `matched_models.R`) | `models_out.txt` |
| `robust.R` | Robustness checks, time per decision (M8), moderators (M9) | `robust_out.txt` |
| `m9.R` | Re-run of the M9 moderator models | `m9_out.txt` |
| `m1_weights.R` | M1 contrast with equal and with observed weights over initial correctness | `m1_weights_out.txt` |
| `subject_moderation.R` | Whether the effect of three models on final accuracy differs across the four subjects | `subject_moderation_out.txt` |
| `additional_analyses.R` | Net gain in accuracy, decision-level overreliance, demographic moderators, stimulus correlations, private knowledge and confidence | `additional_analyses_out.txt` |
| `baserates.R` | Results reweighted to the models' natural agreement patterns | `baserates_out.txt` |
| `fit_diagnostics.R` | Singularity and convergence of every reported mixed model | `fit_diagnostics_out.txt` |
| `si_logodds.R` | Condition effects as odds ratios, alongside the probability differences (SI Appendix, S5.3) | `si_logodds_out.txt` |
| `si_tables.R` | Full fixed- and random-effects tables (SI Appendix, S5.2). Runs after `4_matched_adoption/matched_prep.py` | `si_tables_out.txt`, `si_tables.json` |

## 4_matched_adoption

| Script | Does | Writes |
|---|---|---|
| `matched_prep.py` | One outcome per decision and distinct wrong answer; flags the 17 wrong answers shown alone | `WORK_DIR/dm_dedup.csv`, `matched_prep_out.txt` |
| `matched_models.R` | M3 (the 17 wrong answers shown alone, and all wrong answers) and M4, with one outcome per decision | `matched_models_out.txt` |
| `matched_robust.R` | Robustness of M3: excluding ambiguous keys, mathematics, and the fastest 5% | `matched_robust_out.txt` |
| `matched_boot.py` | Adoption of each of the 17 wrong answers; participant and question bootstraps; permutation test by whether another model repeated the answer | `matched_boot.json` |
| `e2_trial_cluster.R` | Matched adoption model with a random intercept for each decision (reads `replication_format/`) | `e2_trial_cluster_out.txt` |

## 5_benchmark_and_simulation

| Script | Does | Writes |
|---|---|---|
| `error_correlation.py` | Error correlation on the full question bank: co-failure by model pair, shared wrong answers and the chance-corrected share of matching wrong answers | `error_correlation_out.txt` |
| `bench_policy.py` | Pattern frequencies in the question bank and benchmark summaries at ρ = 0.35 | `bench_policy.json` |
| `rho_calibrate.py` | ρ calibrated so that the shared-signal model reproduces the observed share of matching wrong answers | `rho_calibrate.json` |
| `benchmark_model.py` | The shared-signal model and Bayes-optimal decision (SI Appendix, S12), used by `benchmark.py` | – |
| `benchmark.py` | Bayesian benchmark at the calibrated ρ, with sensitivity settings | `WORK_DIR/benchmark.csv`, `benchmark.json` |
| `bench_qrange.py` | Benchmark adoption of a lone and a repeated wrong answer across priors from 0.17 to 0.70 | `bench_qrange.json` |
| `benchmark_confidence.py` | Benchmark with a confidence-informed prior, at the calibrated ρ | `benchmark_confidence_out.txt` |
| `deploy.py` | Deployment simulation: single vendors, all three, majority and Bayes-optimal, under the question bank's patterns and under ρ = 0.37, 0 and 0.5 | `deploy.json` |
| `reweighting.py` | Final accuracy reweighted to the question bank's patterns | `reweighting.json` |
| `si_extra.py` | Decision-level adoption by pattern (Table 1), reweighted adoption, benchmark excess with intervals, private knowledge | `si_extra.json` |

## 6_figures

| Script | Does | Writes |
|---|---|---|
| `fig1.py` | Fig 1 | `figs/fig1_design.png` |
| `figures.py` | Figs 2–5 | `figs/fig2_accuracy_harm.png`, `fig3_adoption_by_others.png`, `fig4_benchmark.png`, `fig5_policies.png` |

Preregistration (https://osf.io/nrmke) labels map to the paper's as prereg C2 → C1, T2 → T1, T4 → T2; the paper's C2
(one model with reasoning) was added after the preregistration.
