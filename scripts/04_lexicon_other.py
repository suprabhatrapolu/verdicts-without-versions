"""Rough prevalence indicator for LIAR, MultiFC and QuanTemp (Section 3.4, footnote): claims with a digit
and a term from the prevalence lexicon in data/lexicon.json."""
import os, re, json, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
lex = json.load(open(f'{D}/lexicon.json'))
ECON = [v for k, v in lex.items() if k.startswith('prevalence')][0]
e, n = re.compile('|'.join(ECON), re.I), re.compile(r'\d')


def rep(name, t):
    t = pd.Series(t).dropna().astype(str); m = t.str.contains(e) & t.str.contains(n)
    print(f'{name}: n={len(t)} matched={m.sum()} ({m.mean():.1%})')


rep('LIAR', pd.concat([pd.read_json(f'{D}/raw/liar/{s}.jsonl', lines=True) for s in ['train', 'test']]).text)
rep('MultiFC', pd.concat([pd.read_csv(f'{D}/raw/multifc/{s}.csv') for s in ['train', 'dev', 'test']]).claim)
q = []
for s in ['train', 'val', 'test']:
    q += json.load(open(f'{D}/raw/quantemp/{s}_claims_quantemp.json'))
rep('QuanTemp', [x['claim'] for x in q])
