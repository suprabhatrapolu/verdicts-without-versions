"""Table 2 with 95% confidence intervals from a bootstrap that resamples countries
(country-years within a country are not independent). Also reports the share of
first-published growth rates that a verifier applying the 0.25-point tolerance of
Section 4.1 would now mark Refuted if a claim had quoted the first print exactly."""
import json, os, random, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(HERE, '..', 'data', 'derived', 'wdi_growth_first_vs_current.json')))
for r in rows:
    r['rev'] = abs(r['cur'] - r['first'])
B = 2000
random.seed(20261207)


def shares(rs):
    n = len(rs)
    return {t: sum(r['rev'] >= t for r in rs) / n for t in (0.25, 0.5, 1.0)}, statistics.median(r['rev'] for r in rs)


def boot(rs):
    by = {}
    for r in rs:
        by.setdefault(r['c'], []).append(r)
    cs = list(by)
    out = {t: [] for t in (0.25, 0.5, 1.0)}
    for _ in range(B):
        sample = [r for c in random.choices(cs, k=len(cs)) for r in by[c]]
        s, _m = shares(sample)
        for t in out:
            out[t].append(s[t])
    ci = {}
    for t, v in out.items():
        v.sort()
        ci[t] = (v[int(0.025 * B)], v[int(0.975 * B) - 1])
    return ci


groups = [('All countries', rows)]
order = ['Sub-Saharan Africa', 'South Asia', 'Middle East, North Africa, Afghanistan & Pakistan',
         'East Asia & Pacific', 'Latin America & Caribbean', 'Europe & Central Asia', 'North America']
for g in order:
    groups.append((g, [r for r in rows if r['region'] == g]))
for g in ['Low income', 'Lower middle income', 'Upper middle income', 'High income']:
    groups.append((g, [r for r in rows if r['income'] == g]))
res = []
for name, rs in groups:
    s, med = shares(rs)
    ci = boot(rs)
    ncountries = len({r['c'] for r in rs})
    res.append(dict(group=name, n=len(rs), countries=ncountries, median=round(med, 2),
                    **{f'ge{t}': round(100 * s[t]) for t in s},
                    **{f'ge{t}_ci': (round(100 * ci[t][0]), round(100 * ci[t][1])) for t in ci}))
    print(f"{name[:40]:40s} n={len(rs):5d} c={ncountries:3d} >=0.25 {100*s[0.25]:.0f}% [{100*ci[0.25][0]:.0f},{100*ci[0.25][1]:.0f}]"
          f"  >=0.5 {100*s[0.5]:.0f}% [{100*ci[0.5][0]:.0f},{100*ci[0.5][1]:.0f}]  >=1 {100*s[1.0]:.0f}% [{100*ci[1.0][0]:.0f},{100*ci[1.0][1]:.0f}]  median {med:.2f}")
json.dump(res, open(os.path.join(HERE, '..', 'data', 'derived', 'table2_with_ci.json'), 'w'), indent=1)
