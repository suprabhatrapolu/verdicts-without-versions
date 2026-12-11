"""Section 3.5: agreement between the first coding (model-proposed codes reviewed by the author)
and an independent second coding of the 219 AVeriTeC candidate claims.

Reads data/coded/second_coding_219.csv (row identifiers and both codes only) and prints the
number of claims, observed agreement, Cohen's kappa and the direction of each disagreement.
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, '..', 'data', 'coded', 'second_coding_219.csv'))
first = pd.read_csv(os.path.join(HERE, '..', 'data', 'coded', 'averitec_official_stats_codes.csv')).set_index('row').official_statistic
assert (df.row.map(first) == df.official_statistic_coder1).all(), 'first coding does not match averitec_official_stats_codes.csv'

a, b = df.official_statistic_coder1, df.official_statistic_coder2
n = len(df)
po = (a == b).mean()
pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
kappa = (po - pe) / (1 - pe)
print(f'claims: {n}')
print(f'coded 1: first {a.sum()}, second {b.sum()}')
print(f'agreement: {(a == b).sum()} of {n} ({po:.1%}); Cohen kappa {kappa:.3f}')
print(f'disagreements: {(a != b).sum()} (second coder 1 where first 0: {((a == 0) & (b == 1)).sum()}; '
      f'first 1 where second 0: {((a == 1) & (b == 0)).sum()})')
print('rows where the codings differ:', df.loc[a != b, 'row'].tolist())
