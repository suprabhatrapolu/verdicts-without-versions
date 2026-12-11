"""Kenya's real GDP growth for 2018 in every archived edition of the World Development Indicators
(Section 1, Section 3.5 and Figure 1b). Requires data/raw/wdi from 06_wdi_fetch.py (included)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, '..', 'data', 'raw', 'wdi')
prev = None
for v in sorted(json.load(open(f'{W}/versions.json'))):
    f = f'{W}/NY.GDP.MKTP.KD.ZG_{v}.json'
    if not os.path.exists(f):
        continue
    val = [r[2] for r in json.load(open(f)) if r[0] in ('KEN', 'Kenya') and r[1] == 'YR2018']
    if val and (prev is None or abs(val[0] - prev) > 1e-6):
        print(f'edition {v}: {val[0]:.3f}%  (changed)' if prev is not None else f'edition {v}: {val[0]:.3f}%  (first published)')
        prev = val[0]
cur = [r[2] for r in json.load(open(f'{W}/NY.GDP.MKTP.KD.ZG_current.json')) if r[0] == 'KEN' and r[1] == 'YR2018']
print(f'current database: {cur[0]:.3f}%')

# Section 2.2: growth rates for 2010-2019 in the last edition before Kenya's 2021 revision and rebasing
# (September 2021) and the first edition after it (December 2021).
def kenya(v):
    return {r[1]: r[2] for r in json.load(open(f'{W}/NY.GDP.MKTP.KD.ZG_{v}.json'))
            if r[0] in ('KEN', 'Kenya') and r[2] is not None}

before, after = kenya('202109'), kenya('202112')
years = [f'YR{y}' for y in range(2010, 2020)]
diff = [after[y] - before[y] for y in years]
print(f'2010-2019, edition 202109 -> 202112: mean growth {sum(before[y] for y in years)/10:.2f}% -> '
      f'{sum(after[y] for y in years)/10:.2f}%; mean change {sum(diff)/10:+.2f} points a year')
