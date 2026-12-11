"""US real GDP growth in 2018 across ALFRED vintages of GDPC1, on the fourth-quarter-over-fourth-quarter
measure the speaker used and on the annual-average measure (Table 1). Verdicts on "3.1%" use the absolute
tolerance for rates of Section 4.1 (0.25 percentage points), with a sensitivity check."""
import csv, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', 'data', 'alfred')
VINTAGES = ['2019-03-20', '2019-03-29', '2019-07-27', '2020-08-01', '2021-07-31', '2022-10-01', '2023-09-29', '2026-12-04']


def load(v):
    f = os.path.join(A, f'GDPC1_{v}.csv')
    if not os.path.exists(f):
        subprocess.run(['curl', '-sS', '-o', f, f'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=GDPC1&vintage_date={v}'], check=True)
    return {x[0]: float(x[1]) for x in list(csv.reader(open(f)))[1:] if x[1] not in ('.', '')}


def measures(d):
    q4 = (d['2018-10-01'] / d['2017-10-01'] - 1) * 100
    ann = (sum(d[f'2018-{m:02d}-01'] for m in (1, 4, 7, 10)) / sum(d[f'2017-{m:02d}-01'] for m in (1, 4, 7, 10)) - 1) * 100
    return q4, ann


def verdict(x, tol):
    return 'Supported' if abs(x - 3.1) <= tol + 1e-9 else 'Refuted'


for v in VINTAGES:
    q4, ann = measures(load(v))
    print(f'{v}  Q4/Q4 {q4:.2f}% {verdict(q4, 0.25):9s} | annual average {ann:.2f}% {verdict(ann, 0.25)}')
print('\nSensitivity: verdict at the claim date (2019-03-20) and now (2026-12-04)')
a, b = measures(load('2019-03-20')), measures(load('2026-12-04'))
for tol in (0.05, 0.10, 0.25, 0.50):
    print(f'  tolerance {tol:.2f} pp: Q4/Q4 {verdict(a[0], tol)} -> {verdict(b[0], tol)}; '
          f'annual average {verdict(a[1], tol)} -> {verdict(b[1], tol)}')
