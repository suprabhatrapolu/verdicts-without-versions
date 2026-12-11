"""Table 2: first-published vs current real GDP growth by region and income group (WDI archives)."""
"""First-published vs current GDP growth across countries, from WDI Database Archives (World Bank API source 57) and current WDI."""
import json, os, glob, statistics, collections
import os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'raw', 'wdi')
S = 'NY.GDP.MKTP.KD.ZG'
versions = [v for v in json.load(open(f'{W}/versions.json')) if int(v[:4]) >= 2001]
first = {}  # (country, year) -> (version, value)
for v in sorted(versions):
    f = f'{W}/{S}_{v}.json'
    if not os.path.exists(f): continue
    for c, t, val in json.load(open(f)):
        k = (c, int(t[2:]))
        if k not in first: first[k] = (v, val)
cur = {}
for c, t, val in json.load(open(f'{W}/{S}_current.json')):
    cur[(c, int(t[2:]))] = val
meta = {m['id']: m for m in json.load(open(f'{W}/countries.json'))}
iso2to3 = {m['iso2Code']: m['id'] for m in meta.values()}
def country_meta(c):
    m = meta.get(c) or meta.get(iso2to3.get(c, ''))
    return m
rows = []
for (c, y), (v, fv) in first.items():
    m = country_meta(c)
    if not m or m['region']['id'] == 'NA' or m['region']['value'].strip() == 'Aggregates': continue
    key3 = m['id']
    cv = cur.get((key3, y))
    if cv is None or y < 2005 or y > 2019: continue
    # first estimate must be published within 3 years of the reference year
    if int(v[:4]) > y + 3: continue
    rows.append(dict(c=key3, y=y, v=v, first=fv, cur=cv, region=m['region']['value'].strip(), income=m['incomeLevel']['value'].strip()))
print('country-years:', len(rows), 'countries:', len({r['c'] for r in rows}))
def summ(rs, label):
    if not rs: return
    ab = [abs(r['cur'] - r['first']) for r in rs]
    d1 = sum(round(r['cur'], 1) != round(r['first'], 1) for r in rs) / len(rs)
    print(f"{label:38s} n={len(rs):5d}  differs at 0.1pp: {d1:.0%}  |rev|>=0.5pp: {sum(a>=0.5 for a in ab)/len(ab):.0%}  >=1pp: {sum(a>=1 for a in ab)/len(ab):.0%}  >=2pp: {sum(a>=2 for a in ab)/len(ab):.0%}  median |rev| {statistics.median(ab):.2f}pp  sign change: {sum((r['first']>0)!=(r['cur']>0) for r in rs)/len(rs):.1%}")
summ(rows, 'All countries')
for inc in ['High income', 'Upper middle income', 'Lower middle income', 'Low income']:
    summ([r for r in rows if r['income'] == inc], inc)
for reg in sorted({r['region'] for r in rows}):
    summ([r for r in rows if r['region'] == reg], reg)
for c in ['USA', 'GBR', 'DEU', 'IND', 'KEN', 'NGA', 'GHA', 'ZAF', 'CHN', 'BRA', 'IDN']:
    rs = [r for r in rows if r['c'] == c]
    summ(rs, c)
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'derived', 'wdi_growth_first_vs_current.json'), 'w'))
