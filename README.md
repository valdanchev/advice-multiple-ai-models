# Data and code for "Advice from multiple AI models reduces overreliance only when their errors diverge"

Valentin Danchev, Queen Mary University of London (v.danchev@qmul.ac.uk; ORCID 0000-0002-7563-0168)

This repository holds the analysis code, study materials, aggregate data and a simulated dataset for Studies 1–2
(N = 441) of the paper. In two online experiments, participants answered 32 multiple-choice questions from MMLU-Pro,
saw the answers of one or three large language models (GPT-4o, Claude 3.5 Sonnet, Llama 3.1 70B), with or without
the models' reasoning, and could revise their answer.

The paper studies overreliance on AI. It asks whether advice from three AI models built by different developers, rather
than one, reduces how often people adopt a wrong AI answer, and whether this depends on the models making the same
errors. Seeing three models reduced the adoption of wrong answers, but only when the models' errors diverged. A wrong
answer repeated by a second model was adopted as often as a single model's wrong answer.

- Preprint: Danchev, V. (2026). Advice from multiple AI models reduces overreliance only when their errors diverge.
  SSRN. https://ssrn.com/abstract=7796905, https://doi.org/10.2139/ssrn.7796905
- Preregistration: https://osf.io/nrmke, https://doi.org/10.17605/OSF.IO/NRMKE
- Archived release (Zenodo, all versions): https://doi.org/10.5281/zenodo.24534743

## What is included in the repository

| Folder | What it holds |
|---|---|
| `code/` | The analysis scripts, one copy for both the study data and the simulated data, in six folders by research stage (see `code/README.md`). |
| `run_all.sh` | Runs every script in order: `bash run_all.sh simulated` or `bash run_all.sh study`. |
| `data/` | `data/simulated/`: a **simulated dataset** with the study's structure, on which every script runs. `data/study/`: empty; the study data are not posted (see *Data access*). |
| `outputs/` | `outputs/study/`: the outputs of every script on the study data, which give every number, table and figure in the paper and its Supplementary Information. `outputs/simulated/`: the same outputs on the simulated data, which are **not** the paper's results. |
| `materials/` | The survey print-outs for all four conditions, the post-study check of the 32 answer keys, and the stimuli (`materials/stimuli/`): the 32 MMLU-Pro questions, the advice shown, the design, and the public MMLU-Pro model outputs. |
| `aggregate_data/` | Aggregate study data (counts and rates by condition, question, model and advice pattern; demographics by condition with small cells suppressed), and the script that produced them. The paper's raw rates can be recomputed from these. |

Condition labels: C1, one model (answers only); T1, three models (answers only); T2, three models with reasoning;
C2, one model with reasoning. In the preregistration, C1, T1 and T2 are labelled C2, T2 and T4; C2 was added after the
preregistration.

## How to run

From the repository root:

```bash
bash run_all.sh simulated        # every analysis on the simulated data; writes outputs/simulated/ (about 15 minutes)
bash run_all.sh study            # the same on the study data, once placed in data/study/; writes outputs/study/
```

Intermediate files (trial-level data and fitted models) go to `work/`, which is not part of the repository.

## From paper to code

The Supplementary Information names the script and output file behind each result as "(code: script → output)".
Scripts are in `code/`, by stage; outputs are in `outputs/study/` (figures in `outputs/study/figs/`).

| In the paper | Script(s) | Output(s) |
|---|---|---|
| Fig 1 (design) | `6_figures/fig1.py` | `figs/fig1_design.png` |
| Fig 2 (accuracy and AI-induced errors) | `6_figures/figures.py` | `figs/fig2_accuracy_harm.png` |
| Fig 3 (adoption by what the other models said) | `4_matched_adoption/matched_boot.py`, `6_figures/figures.py` | `matched_boot.json`, `figs/fig3_adoption_by_others.png` |
| Table 1 (adoption of a wrong answer by what the other two models said) | `5_benchmark_and_simulation/si_extra.py` | `si_extra.json` (`n_by_others`, `bench_cols`) |
| Fig 4 (observed and Bayes-optimal adoption) | `5_benchmark_and_simulation/benchmark.py`, `6_figures/figures.py` | `benchmark.json`, `figs/fig4_benchmark.png` |
| Fig 5 (deployment simulation) | `5_benchmark_and_simulation/deploy.py`, `6_figures/figures.py` | `deploy.json`, `figs/fig5_policies.png` |
| Model-estimated effects in the main text (M1–M7) | `3_mixed_models/models.R`, `4_matched_adoption/matched_models.R` | `models_out.txt`, `matched_models_out.txt` |
| S1.4 Advice patterns in the design and the question bank | `3_mixed_models/baserates.R` | `baserates_out.txt` |
| S3 Preregistered tests; S4 Balance between conditions | `2_preregistered_tests/prereg_tests.py`, `arm_diffs.py` | `prereg_tests_out.txt`, `arm_diffs.json` |
| S5.2 Mixed-model estimates | `3_mixed_models/si_tables.R` | `si_tables_out.txt`, `si_tables.json` |
| S5.3 Probability differences and odds ratios | `3_mixed_models/si_logodds.R`, `m1_weights.R`, `4_matched_adoption/matched_models.R` | `si_logodds_out.txt`, `m1_weights_out.txt`, `matched_models_out.txt` |
| S5.4 Fit diagnostics | `3_mixed_models/fit_diagnostics.R`, `4_matched_adoption/matched_models.R` | `fit_diagnostics_out.txt`, `matched_models_out.txt` |
| S6 Matched adoption of the same wrong answer | `4_matched_adoption/` (all five scripts) | `matched_prep_out.txt`, `matched_models_out.txt`, `matched_boot.json`, `matched_robust_out.txt`, `e2_trial_cluster_out.txt` |
| S7 Adoption by what the other two models said | `4_matched_adoption/matched_models.R` | `matched_models_out.txt` |
| S8 Time per decision | `3_mixed_models/robust.R` | `robust_out.txt` |
| S9 Robustness checks | `3_mixed_models/robust.R`, `baserates.R`, `4_matched_adoption/matched_robust.R`, `5_benchmark_and_simulation/reweighting.py` | `robust_out.txt`, `baserates_out.txt`, `matched_robust_out.txt`, `reweighting.json` |
| S10 Moderators | `3_mixed_models/m9.R`, `additional_analyses.R`, `subject_moderation.R` | `m9_out.txt`, `additional_analyses_out.txt`, `subject_moderation_out.txt` |
| S11 Error correlation between the models | `5_benchmark_and_simulation/error_correlation.py`, `rho_calibrate.py` | `error_correlation_out.txt`, `rho_calibrate.json` |
| S12 Bayesian benchmark | `1_data/derive.py`, `5_benchmark_and_simulation/bench_policy.py`, `benchmark_model.py`, `benchmark.py`, `bench_qrange.py`, `benchmark_confidence.py`, `si_extra.py` | `params.json`, `bench_policy.json`, `benchmark.json`, `bench_qrange.json`, `benchmark_confidence_out.txt`, `si_extra.json` |
| S13 Deployment simulation | `5_benchmark_and_simulation/deploy.py` | `deploy.json` |

## Data access

Under the consent participants gave (participant information sheet approved by the Queen Mary Business School
Research Ethics Committee, DSREC107), individual-level data cannot be shared publicly but may be shared with qualified researchers.
The anonymised trial-level data are therefore not posted here. Qualified researchers can request them from the
author with a research plan and a data management plan; from October 2027 they will be held under controlled access
at the UK Data Service. Anyone who has been granted access to the anonymised trial-level data, including reviewers during peer review, can
reproduce every number, table and figure in the paper by placing the files in `data/study/` and running
`bash run_all.sh study` (see `data/study/README.md`). With the anonymised files and the versions listed under
Requirements, the outputs match those in `outputs/study/`. Other versions or platforms can change model estimates and
bootstrap intervals in the last decimal places.

## Requirements

- Python 3.10+ with pandas, numpy, scipy and matplotlib.
- R 4.3+ with lme4 (1.1-35), emmeans (1.10), sandwich, lmtest and jsonlite.
- Tested with Python 3.13 (pandas 3.0.5, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2) and R 4.3.3 (lme4 1.1-35.1,
  optimizer bobyqa; emmeans 1.10.0, sandwich 3.1-0, lmtest 0.9-40, jsonlite 1.8.8). With these versions,
  `bash run_all.sh simulated` reproduces `outputs/simulated/` exactly.

## Licence and citation

Code: MIT (`LICENSE`). Data, materials and documentation: CC BY 4.0, except content from MMLU-Pro, which remains
under Apache 2.0 (`LICENSE-DATA.md`). If you use these materials, please cite the paper and this archive
(`CITATION.cff`).
