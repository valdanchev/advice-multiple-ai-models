#!/usr/bin/env bash
# Runs every analysis in the paper, in order. Run from the repository root:
#   bash run_all.sh simulated [seed]   the simulated data (included); writes outputs/simulated/
#   bash run_all.sh study              the study data (not included; see data/study/README.md); writes outputs/study/
# Each script's console output goes to a text file in the outputs folder, named after the script.
set -euo pipefail
MODE="${1:-simulated}"
case "$MODE" in simulated|study) ;; *) echo "usage: bash run_all.sh simulated [seed] | study"; exit 1 ;; esac

export CODE_DIR=code MAT_DIR=materials/stimuli DATA_DIR="data/$MODE" WORK_DIR="work/$MODE" OUT_DIR="outputs/$MODE"
REPL="$DATA_DIR/replication_format"
mkdir -p "$WORK_DIR" "$OUT_DIR/figs"
[ "$MODE" = simulated ] && mkdir -p "$REPL"
py() { python3 -I "$CODE_DIR/$1" "${@:3}" > "$OUT_DIR/$2" 2>&1; echo "  $1"; }
r()  { Rscript "$CODE_DIR/$1" "${@:3}" > "$OUT_DIR/$2" 2>&1; echo "  $1"; }

echo "1. Data"
if [ "$MODE" = simulated ]; then
  py 1_data/simulate_data.py simulate_log.txt "${2:-20251017}"
elif [ -f "$DATA_DIR/raw/a.csv" ]; then
  py 1_data/build_trials.py build_console.txt        # from the two Qualtrics exports
else
  [ -f "$DATA_DIR/trials_raw.csv" ] || { echo "No study data in $DATA_DIR (see data/study/README.md)"; exit 1; }
fi
py 1_data/derive.py derive_log.txt

echo "2. Preregistered tests"
py 2_preregistered_tests/prereg_tests.py prereg_tests_out.txt "$REPL"
py 2_preregistered_tests/arm_diffs.py arm_diffs_out.txt "$REPL"

echo "3. Mixed models"
r 3_mixed_models/models.R models_out.txt
r 3_mixed_models/robust.R robust_console.txt                   # also writes robust_out.txt
r 3_mixed_models/m9.R m9_console.txt                           # also writes m9_out.txt
r 3_mixed_models/m1_weights.R m1_weights_out.txt
r 3_mixed_models/subject_moderation.R subject_moderation_out.txt
r 3_mixed_models/additional_analyses.R additional_analyses_out.txt
r 3_mixed_models/baserates.R baserates_out.txt
r 3_mixed_models/fit_diagnostics.R fit_diagnostics_out.txt
r 3_mixed_models/si_logodds.R si_logodds_out.txt

echo "4. Matched adoption"
py 4_matched_adoption/matched_prep.py matched_prep_out.txt
r 4_matched_adoption/matched_models.R matched_models_out.txt
r 4_matched_adoption/matched_robust.R matched_robust_out.txt
py 4_matched_adoption/matched_boot.py matched_boot_out.txt
r 4_matched_adoption/e2_trial_cluster.R e2_trial_cluster_out.txt "$REPL"
r 3_mixed_models/si_tables.R si_tables_out.txt                 # needs dm_dedup.csv from matched_prep.py

echo "5. Benchmark and simulation"
py 5_benchmark_and_simulation/error_correlation.py error_correlation_out.txt
py 5_benchmark_and_simulation/bench_policy.py bench_policy_log.txt
py 5_benchmark_and_simulation/rho_calibrate.py rho_calibrate_out.txt
py 5_benchmark_and_simulation/benchmark.py benchmark_out.txt  # uses benchmark_model.py
py 5_benchmark_and_simulation/bench_qrange.py bench_qrange_out.txt
py 5_benchmark_and_simulation/benchmark_confidence.py benchmark_confidence_out.txt
py 5_benchmark_and_simulation/deploy.py deploy_out.txt
py 5_benchmark_and_simulation/reweighting.py reweighting_out.txt
py 5_benchmark_and_simulation/si_extra.py si_extra_out.txt

echo "6. Figures"
py 6_figures/fig1.py fig1_log.txt
py 6_figures/figures.py figures_log.txt

echo "done: $OUT_DIR"
