"""Decision-level matched adoption: each distinct wrong option counted once per decision; strict matching keeps
only the 17 wrong answers shown alone in the one-model conditions and the same answer on the same question in the
three-model conditions."""
import pandas as pd
dm = pd.read_csv('intermediate/dm.csv', dtype={'item': str})
u = dm.drop_duplicates(['pid', 'item', 'ans_m']).copy()          # one outcome per decision and distinct wrong option
alone = set(map(tuple, u[u.n_llm == 1][['item', 'ans_m']].drop_duplicates().values))
u['matched'] = [int((i, a) in alone) for i, a in zip(u.item, u.ans_m)]
u['pair'] = u.item + ':' + u.ans_m
u.to_csv('intermediate/dm_dedup.csv', index=False)
s = u[u.matched == 1]
print('rows: all', len(dm), 'dedup', len(u), 'strict matched', len(s))
print(s.groupby(['n_llm', 'exp']).adopt_m.agg(['mean', 'size']))
