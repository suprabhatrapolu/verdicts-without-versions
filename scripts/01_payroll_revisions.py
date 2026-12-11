"""First-print versus current monthly change in US nonfarm payrolls, Jan 2015 - Dec 2024 (Section 2.1).
First print: value in the ALFRED vintage in force on the 15th of the following month. Current: vintage of 2026-12-04."""
import csv, os, statistics, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', 'data', 'alfred')
def fetch(v):
    f = os.path.join(A, f'PAYEMS_{v}.csv')
    if not os.path.exists(f):
        subprocess.run(['curl', '-sS', '-o', f, f'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=PAYEMS&vintage_date={v}'], check=True)
    r = list(csv.reader(open(f))); return {x[0]: float(x[1]) for x in r[1:] if x[1] not in ('.', '')}
cur = fetch('2026-12-04'); rows = []
for y in range(2015, 2025):
    for m in range(1, 13):
        ny, nm = (y, m + 1) if m < 12 else (y + 1, 1)
        v = fetch(f'{ny}-{nm:02d}-15'); k = f'{y}-{m:02d}-01'
        py, pm = (y, m - 1) if m > 1 else (y - 1, 12); kp = f'{py}-{pm:02d}-01'
        assert max(v) == k, (k, max(v))
        rows.append(dict(month=k[:7], first=v[k] - v[kp], current=cur[k] - cur[kp]))
covid = {f'2020-{m:02d}' for m in range(3, 13)}
def summary(rs, label):
    ab = [abs(r['current'] - r['first']) for r in rs]
    flips = [r['month'] for r in rs if (r['first'] > 0) != (r['current'] > 0)]
    print(f"{label}: n={len(rs)} median |rev|={statistics.median(ab):.0f}k; >=1k {sum(a>=1 for a in ab)/len(ab):.0%}; "
          f">=50k {sum(a>=50 for a in ab)/len(ab):.0%}; >=100k {sum(a>=100 for a in ab)/len(ab):.0%}; sign changes {flips}")
summary(rows, 'All months'); summary([r for r in rows if r['month'] not in covid], 'Excluding Mar-Dec 2020')
for r in rows:
    if r['month'] in ('2017-09', '2024-06'): print(r)
# BLS gives about +/-122,000 as the 90% confidence interval for the monthly change in total
# nonfarm employment (Employment Situation technical note, 2026).
for lab, rs in [('All months', rows), ('Excluding Mar-Dec 2020', [r for r in rows if r['month'] not in covid])]:
    big = [r for r in rs if abs(r['current'] - r['first']) > 122]
    print(f'{lab}: revised by more than 122,000: {len(big)} of {len(rs)} ({len(big)/len(rs):.0%})')
