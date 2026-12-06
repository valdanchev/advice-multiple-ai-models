"""Decision-level matched adoption: each distinct wrong option counted once per decision; strict matching keeps
only the 17 wrong answers shown alone in the one-model conditions and the same answer on the same question in the
three-model conditions."""
import os  # folders are set by run_all.sh; the defaults run the simulated data from the repository root
WORK, OUT, MAT, DATA, CODE = (os.environ.get(k, v) for k, v in (("WORK_DIR", "work/simulated"), ("OUT_DIR", "outputs/simulated"), ("MAT_DIR", "materials/stimuli"), ("DATA_DIR", "data/simulated"), ("CODE_DIR", "code")))
import pandas as pd
dm = pd.read_csv(f'{WORK}/dm.csv', dtype={'item': str})
u = dm.drop_duplicates(['pid', 'item', 'ans_m']).copy()          # one outcome per decision and distinct wrong option
alone = set(map(tuple, u[u.n_llm == 1][['item', 'ans_m']].drop_duplicates().values))
u['matched'] = [int((i, a) in alone) for i, a in zip(u.item, u.ans_m)]
u['pair'] = u.item + ':' + u.ans_m
u.to_csv(f'{WORK}/dm_dedup.csv', index=False)
s = u[u.matched == 1]
print('rows: all', len(dm), 'dedup', len(u), 'strict matched', len(s))
print(s.groupby(['n_llm', 'exp']).adopt_m.agg(['mean', 'size']))
