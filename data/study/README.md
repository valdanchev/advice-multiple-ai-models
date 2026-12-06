# Study data (not included)

Under the consent participants gave (participant information sheet approved by the Queen Mary Business School
Research Ethics Committee, DSREC107), individual-level data cannot be shared publicly but may be shared with
qualified researchers. Qualified researchers can request the anonymised trial-level data from the author with a
research plan and a data management plan; from October 2027 they will be held under controlled access at the UK Data
Service. The outputs of every script on these data are in `outputs/study/`.

To reproduce the paper's numbers, place the anonymised files here, in the same format as `data/simulated/`:

```
data/study/trials_raw.csv
data/study/participants.csv
data/study/replication_format/trials.csv
data/study/replication_format/participants.csv
```

and run `bash run_all.sh study` from the repository root. The outputs go to `outputs/study/`.

The author's own run starts one step earlier, from the two Qualtrics exports (`data/study/raw/a.csv` for conditions
C1, T1 and T2, and `data/study/raw/b.csv` for C2), which `code/1_data/build_trials.py` turns into the files above.
These exports contain identifiers and are not shared.

Nothing placed in this folder is tracked by git (see `.gitignore`).
