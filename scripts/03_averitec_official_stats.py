"""AVeriTeC analysis (Section 3.5): numerical claims, lexicon filter, codes, labels, locations,
income groups, statement-level counts, fact-checking organisations and lexicon recall.

Codes are in data/coded/averitec_official_stats_codes.csv (row index into train+dev concatenated in
that order). The recall estimate uses data/coded/recall_sample_codes.csv: random samples (seed
20261207) of 100 numerical claims outside the lexicon set and 100 non-numerical claims, coded by the
same procedure. Income groups: World Bank classification for fiscal year 2027
(data/raw/wb_countries_fy2027.json)."""
import os, re, json, difflib, pandas as pd
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
a = pd.concat([pd.read_parquet(f'{D}/raw/averitec/train.parquet').assign(split='train'),
               pd.read_parquet(f'{D}/raw/averitec/dev.parquet').assign(split='dev')]).reset_index(drop=True)
a['numerical'] = a.claim_types.apply(lambda ts: 'Numerical Claim' in list(ts))
lex = json.load(open(f'{D}/lexicon.json'))
ECON = [v for k, v in lex.items() if k.startswith('averitec')][0]
a['econ'] = a.claim.str.contains(re.compile('|'.join(ECON), re.I))
codes = pd.read_csv(f'{D}/coded/averitec_official_stats_codes.csv')
cand = a[a.numerical & a.econ]
assert sorted(cand.index) == sorted(codes.row), 'lexicon set does not match coded rows'
pos = set(codes[codes.official_statistic == 1].row)
o = a.loc[sorted(pos)]
pct = lambda n, d: f'{n}/{d} ({100 * n / d:.1f}%)'
print('claims', len(a), '| numerical', pct(a.numerical.sum(), len(a)), '| lexicon candidates', len(cand), '| official statistics', len(o))
print('share of numerical', pct(len(o), a.numerical.sum()), '| share of all', pct(len(o), len(a)))

print('\nLabels')
for name, df in [('all', a), ('numerical', a[a.numerical]), ('official statistics', o)]:
    print(f'  {name}: Supported {pct((df.label == "Supported").sum(), len(df))}', df.label.value_counts().to_dict() if name == 'official statistics' else '')

print('\nLocations (annotations):', o.location_ISO_code.fillna('none').value_counts().to_dict())
wb = {c['iso2Code']: c['incomeLevel']['value'] for c in json.load(open(f'{D}/raw/wb_countries_fy2027.json'))[1]}
lmic = lambda x: wb.get(x) in ('Low income', 'Lower middle income', 'Upper middle income')
loc = lambda x: x if isinstance(x, str) and x not in ('', 'nan') else None
a['loc'] = a.location_ISO_code.apply(loc)

# Statement-level grouping: same fact-check article and normalised-text similarity >= 0.75.
norm = lambda t: re.sub(r'[^a-z0-9.% ]', '', str(t).lower()).replace('kenyan', 'kenya').strip()
a['n'] = a.claim.apply(norm)
rep = {}
for art, g in a.groupby(a.fact_checking_article.fillna('NA')):
    reps = []
    for i in g.index:
        for j in reps:
            if difflib.SequenceMatcher(None, a.at[j, 'n'], a.at[i, 'n']).ratio() >= 0.75:
                rep[i] = j; break
        else:
            reps.append(i); rep[i] = i
a['stmt'] = pd.Series(rep)
o = a.loc[sorted(pos)]


def geo(df, label):
    for unit, d in [('annotations', df), ('statements', df.drop_duplicates('stmt'))]:
        L = d[d['loc'].notna()]
        print(f'  {label} ({unit}): n={len(d)}, located={len(L)}, low/middle income {pct(int(L["loc"].apply(lmic).sum()), len(L))}, '
              f'US {pct(int((L["loc"] == "US").sum()), len(L))}')


print('\nIncome groups')
for name, df in [('all', a), ('numerical', a[a.numerical]), ('official statistics', o)]:
    geo(df, name)
print('  statement-level locations, official statistics:', o.drop_duplicates('stmt')['loc'].fillna('none').value_counts().to_dict())


def dom(u):
    if not isinstance(u, str):
        return None
    m = re.search(r'web\.archive\.org/web/\d+[a-z_]*/(https?://)?(.*)', u)
    if m:
        u = 'http://' + m.group(2)
    h = urlparse(u).netloc.lower()
    return h[4:] if h.startswith('www.') else h


a['fc'] = a.fact_checking_article.apply(dom); o = a.loc[sorted(pos)]
six = ['NG', 'KE', 'IN', 'GH', 'ZA', 'CN']
print('\nFact-checkers: six-country official-statistics annotations', o[o['loc'].isin(six)].fc.value_counts().to_dict())
print('Africa Check: all claims', pct(int((a.fc == 'africacheck.org').sum()), len(a)), '| official statistics', pct(int((o.fc == 'africacheck.org').sum()), len(o)))

r = pd.read_csv(f'{D}/coded/recall_sample_codes.csv')
num_un = int((a.numerical & ~a.econ).sum()); non = int((~a.numerical).sum())
p1 = r[r['sample'] == 'numerical_unmatched'].official_statistic.mean(); p2 = r[r['sample'] == 'non_numerical'].official_statistic.mean()
missed = p1 * num_un + p2 * non
print(f'\nRecall sample: {int(p1 * 100)}/100 numerical outside lexicon, {int(p2 * 100)}/100 non-numerical; '
      f'estimated missed {missed:.0f}; estimated lexicon recall {len(pos) / (len(pos) + missed):.0%}')
print('positives in recall sample:', a.loc[r[r.official_statistic == 1].row, 'location_ISO_code'].tolist())
