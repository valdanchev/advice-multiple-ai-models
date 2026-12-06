# Outputs

| Folder | What it holds |
|---|---|
| `study/` | The outputs of every script on the study data (N = 441): console outputs (`*_out.txt`), JSON results, `params.json` (model accuracies, priors, pattern frequencies) and Figs 1–5 (`figs/`). These give every number, table and figure in the paper and its Supplementary Information. |
| `simulated/` | The same outputs from `bash run_all.sh simulated`. These are **not** the paper's results (see `data/simulated/README.md`). |

Each file is named after the script that writes it. The README in the repository root maps each result in the paper
to its script and output.
