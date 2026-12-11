"""Re-check every AVeriTeC official-statistics claim about a US series that can be
recomputed from ALFRED vintages (Section 3.5, Table 4).

Each claim is checked against the vintage in force on its claim date (accountability)
and the vintage of 4 December 2026 (currency). Where the claim is ambiguous about the
measure or reference period, we follow the annotators' own evidence. The one exception
is claim 1430 ("real wages went up last year 1.1%", 19 December 2019): the annotation's
question reads the period as 2018, but the fact-check the claim was drawn from
(PolitiFact, 20 December 2019) and the release it cites (BLS Real Earnings, 11 December
2019) give the twelve months to November 2019, which is the reading used here. The
calendar-2018 reading is printed for comparison.

Verdict rule (Section 4.1): rates use an absolute tolerance in percentage points
(default 0.25); levels, counts and changes use a relative tolerance on the magnitude of
the stated value (default 5%). Rankings, comparisons and thresholds are checked as
stated. A compound claim is Supported only if every part is.

Usage: python3 08_us_recheck.py [--sensitivity] [--lag DAYS]
  --lag DAYS  availability lag (delta in Section 4.1): the accountability verdict uses the
              vintage in force DAYS days before the claim date (default 0).
"""
import csv, datetime, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', 'data', 'alfred')
OUT = os.path.join(HERE, '..', 'data', 'derived')
os.makedirs(A, exist_ok=True); os.makedirs(OUT, exist_ok=True)
NOW = '2026-12-04'


def is_csv(f):
    """True if f is an ALFRED CSV (and not, for example, a saved gateway error page)."""
    if not os.path.exists(f):
        return False
    with open(f) as fh:
        return fh.readline().startswith('observation_date')


def load(series, vintage):
    f = os.path.join(A, f'{series}_{vintage}.csv')
    if not is_csv(f):
        url = f'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={series}&vintage_date={vintage}'
        for attempt in range(6):
            subprocess.run(['curl', '-sS', '-m', '120', '-o', f, url])
            if is_csv(f):
                break
            time.sleep(5 * (attempt + 1))
        if not is_csv(f):
            os.remove(f)
            raise RuntimeError(f'could not download {series} for vintage {vintage} from ALFRED')
    rows = list(csv.reader(open(f)))
    return {x[0]: float(x[1]) for x in rows[1:] if len(x) > 1 and x[1] not in ('.', '')}


def latest(d):
    return max(d)


def within_rel(x, stated, tol):
    return abs(x - stated) <= tol * abs(stated)


def within_abs(x, stated, tol):
    return abs(x - stated) <= tol + 1e-9


def ym(y, m):
    return f'{y}-{m:02d}-01'


# Each check returns (verdict_bool, summary_string) for a vintage date v.
def c273(v, tc, tr):  # "USA is setting record job numbers" (21 Jul 2020): record monthly gains in May-Jun 2020
    p = load('PAYEMS', v)
    ks = sorted(p)
    ch = {ks[i]: p[ks[i]] - p[ks[i - 1]] for i in range(1, len(ks))}
    top = max(ch, key=ch.get)
    return top in (ym(2020, 5), ym(2020, 6)), f'largest monthly gain {ch[top]/1000:.2f}M in {top[:7]}'


def c1284(v, tc, tr):  # "As of 2019, unemployment ... at a 49-year low" (2 Feb 2020)
    u = load('UNRATE', v)
    m19 = min(u[k] for k in u if k.startswith('2019'))
    prior = min(u[k] for k in u if '1970-01-01' <= k <= '2018-12-01')
    return m19 < prior, f'2019 low {m19:.1f}%; Jan 1970-Dec 2018 low {prior:.1f}%'


def real_ahe_growth(v, start, end):
    """Growth of real average hourly earnings, all private employees (CES0500000003 deflated by CPIAUCSL)."""
    w = load('CES0500000003', v); c = load('CPIAUCSL', v)
    return 100 * ((w[end] / c[end]) / (w[start] / c[start]) - 1)


def c1430(v, tc, tr):  # "Real wages went up last year 1.1%" (Bernie Sanders, 19 Dec 2019)
    # Reference period: the twelve months to November 2019, the latest month published on the claim date.
    # This is the reading of the fact-check the claim was drawn from (PolitiFact, 20 Dec 2019), which cites
    # the BLS Real Earnings release of 11 Dec 2019: real average hourly earnings, all employees, +1.1%.
    g = real_ahe_growth(v, ym(2018, 11), ym(2019, 11))
    return within_abs(g, 1.1, tr), f'{g:.2f}%'


def c1430_calendar_2018(v, tc, tr):  # alternative reading (the annotation's question: "in 2018"), not used in Table 4
    g = real_ahe_growth(v, ym(2017, 12), ym(2018, 12))
    return within_abs(g, 1.1, tr), f'{g:.2f}%'


def c1529(v, tc, tr):  # "manufacturing jobs have increased by over 600,000" (12 Nov 2019); annotators: since Jan 2017, through Oct 2019
    m = load('MANEMP', v)
    d = m[ym(2019, 10)] - m[ym(2017, 1)]
    return d >= 600 * (1 - tc), f'+{d:.0f}k'


def jobs_since(v, start, end):
    p = load('PAYEMS', v); m = load('MANEMP', v)
    return (p[end] - p[start]) / 1000, (m[end] - m[start])


def c2403(v, tc, tr):  # 5.5M jobs and 600k manufacturing since the election (28 Mar 2019)
    j, mf = jobs_since(v, ym(2016, 11), ym(2019, 2))
    return within_rel(j, 5.5, tc) and within_rel(mf, 600, tc), f'{j:.2f}M; mfg +{mf:.0f}k'


def c2406(v, tc, tr):  # more manufacturing jobs created in 2018 than any year in 21 years
    m = load('MANEMP', v)
    ch = {y: m[ym(y, 12)] - m[ym(y - 1, 12)] for y in range(1998, 2019)}
    return all(ch[y] < ch[2018] for y in range(1998, 2018)), f'2018 +{ch[2018]:.0f}k'


def c2408(v, tc, tr):  # 600,000 manufacturing jobs since the November 2016 election
    j, mf = jobs_since(v, ym(2016, 11), ym(2019, 2))
    return within_rel(mf, 600, tc), f'+{mf:.0f}k'


def c2414(v, tc, tr):  # 5.5 million jobs since the November 2016 election
    j, mf = jobs_since(v, ym(2016, 11), ym(2019, 2))
    return within_rel(j, 5.5, tc), f'{j:.2f}M'


def c2448(v, tc, tr):  # GDP grew 3.1 percent in 2018 (Q4/Q4, the measure the speaker used)
    g = load('GDPC1', v)
    x = 100 * (g[ym(2018, 10)] / g[ym(2017, 10)] - 1)
    return within_abs(x, 3.1, tr), f'{x:.2f}%'


def c2512(v, tc, tr):  # 5.3M jobs incl. over 600k manufacturing (2 Mar 2019); annotators: since Jan 2017, through Jan 2019
    j, mf = jobs_since(v, ym(2017, 1), ym(2019, 1))
    return within_rel(j, 5.3, tc) and mf >= 600 * (1 - tc), f'{j:.2f}M; mfg +{mf:.0f}k'


def c2721(v, tc, tr):  # 5.3M jobs and 600k manufacturing (5 Feb 2019); annotators: since Jan 2017, through Jan 2019
    j, mf = jobs_since(v, ym(2017, 1), ym(2019, 1))
    return within_rel(j, 5.3, tc) and within_rel(mf, 600, tc), f'{j:.2f}M; mfg +{mf:.0f}k'


def c2551(v, tc, tr):  # $7.25 minimum wage buys less than a 1960s minimum wage (19 Feb 2019)
    w = load('FEDMINNFRWG', v); c = load('CPIAUCNS', v)
    cnow = c[ym(2019, 1)]
    best = max(w[k] * cnow / c[k] for k in w if '1960-01-01' <= k <= '1969-12-01' and k in c)
    return 7.25 < best, f'1960s peak ${best:.2f} in Jan 2019 dollars'


def c2589(v, tc, tr):  # trade deficit decreased during Trump's term (11 Feb 2019): 12 months to Nov 2018 vs 2016
    b = load('BOPGSTB', v)
    t12 = -sum(b[ym(y, m)] for (y, m) in [(2017, 12)] + [(2018, m) for m in range(1, 12)]) / 1000
    y16 = -sum(b[ym(2016, m)] for m in range(1, 13)) / 1000
    return t12 < y16, f'${t12:.0f}bn vs ${y16:.0f}bn in 2016'


def c2705(v, tc, tr):  # over 20% of 25-54 year olds not employed, higher than 19 years ago (7 Feb 2019)
    e = load('LNS12300060', v)
    now = 100 - e[ym(2019, 1)]; then = 100 - e[ym(2000, 1)]
    return now >= 20 - tr and now > then, f'{now:.1f}% vs {then:.1f}% in Jan 2000'


def c2731(v, tc, tr):  # Black, Hispanic and Asian unemployment at lowest levels ever recorded (5 Feb 2019); annotators: at claim time
    ok = []; parts = []
    for s in ('LNS14000006', 'LNS14000009', 'LNU04032183'):
        u = load(s, v)
        hist = {k: x for k, x in u.items() if k <= ym(2019, 1)}
        cur = hist[max(hist)]
        ok.append(cur <= min(hist.values()))
        parts.append(f'{cur:.1f} vs low {min(hist.values()):.1f}')
    return all(ok), '; '.join(parts)


def c3077(v, tc, tr):  # "33.1 GDP ... the biggest in history by almost triple" (30 Oct 2020)
    g = load('A191RL1Q225SBEA', v)
    q3 = g[ym(2020, 7)]
    prev = max(x for k, x in g.items() if k < ym(2020, 7))
    return within_abs(q3, 33.1, tr) and q3 / prev >= 2.5, f'{q3:.1f}%; ratio to previous high {q3/prev:.2f}'


def c3214(v, tc, tr):  # lost 22 million jobs, added back 11.6 million (7 Oct 2020)
    p = load('PAYEMS', v)
    lost = (p[ym(2020, 4)] - p[ym(2020, 2)]) / 1000; back = (p[ym(2020, 9)] - p[ym(2020, 4)]) / 1000
    return within_rel(-lost, 22, tc) and within_rel(back, 11.6, tc), f'{lost:.2f}M; +{back:.2f}M'


def c3220(v, tc, tr):  # over thirty million filed for unemployment in recent months (7 Oct 2020)
    # Weeks ending 21 Mar to 26 Sep 2020, the last week published before the claim date.
    c = load('ICNSA', v)
    tot = sum(x for k, x in c.items() if '2020-03-21' <= k <= '2020-09-26') / 1e6
    return tot >= 30 * (1 - tc), f'{tot:.1f}M initial claims since mid-March 2020'


CLAIMS = [
    (273, '2020-07-21', 'Record monthly job gains', c273, 'Conflicting'),
    (1284, '2020-02-02', 'Unemployment at a 49-year low', c1284, 'Supported'),
    (1430, '2019-12-19', 'Real wages up 1.1% last year', c1430, 'Supported'),
    (1529, '2019-11-12', 'Manufacturing jobs up over 600,000', c1529, 'Refuted'),
    (2403, '2019-03-28', '5.5M jobs and 600,000 manufacturing since election', c2403, 'Refuted'),
    (2406, '2019-03-28', 'Most manufacturing jobs in 21 years', c2406, 'Supported'),
    (2408, '2019-03-28', '600,000 manufacturing jobs since election', c2408, 'NEE'),
    (2414, '2019-03-28', '5.5M jobs since election', c2414, 'Supported'),
    (2448, '2019-03-20', 'GDP grew 3.1% in 2018 (Q4/Q4)', c2448, 'Supported'),
    (2512, '2019-03-02', '5.3M jobs, over 600,000 manufacturing', c2512, 'Refuted'),
    (2551, '2019-02-19', 'Minimum wage buys less than in the 1960s', c2551, 'Supported'),
    (2589, '2019-02-11', 'Trade deficit has decreased', c2589, 'Refuted'),
    (2705, '2019-02-07', 'Over 20% of prime-age adults not employed', c2705, 'Conflicting'),
    (2721, '2019-02-05', '5.3M jobs and 600,000 manufacturing', c2721, 'Refuted'),
    (2731, '2019-02-05', 'Minority unemployment at record lows', c2731, 'Refuted'),
    (3077, '2020-10-30', 'Q3 GDP 33.1%, almost triple the record', c3077, 'NEE'),
    (3214, '2020-10-07', 'Lost 22M jobs, added back 11.6M', c3214, 'Supported'),
    (3220, '2020-10-07', 'Over 30M filed for unemployment', c3220, 'Supported'),
]


def shift(date, days):
    return (datetime.date.fromisoformat(date) - datetime.timedelta(days=days)).isoformat()


def run(tc, tr, verbose=False, lag=0):
    rows = []
    for row, tcdate, label, fn, gold in CLAIMS:
        a, sa = fn(shift(tcdate, lag), tc, tr)
        b, sb = fn(NOW, tc, tr)
        rows.append(dict(row=row, claim_date=tcdate, claim=label, gold=gold,
                         accountability='Supported' if a else 'Refuted', at_claim_date=sa,
                         currency='Supported' if b else 'Refuted', at_2026_12_04=sb,
                         flipped=a != b))
        if verbose:
            print(f'{row:5d} {tcdate} {label[:46]:46s} | {"S" if a else "R"} {sa:38s} | {"S" if b else "R"} {sb:38s} | {"FLIP" if a != b else ""}')
    return rows


if __name__ == '__main__':
    lag = int(sys.argv[sys.argv.index('--lag') + 1]) if '--lag' in sys.argv else 0
    if lag:
        print(f'Availability lag: accountability verdicts use the vintage in force {lag} day(s) before each claim date.')
    rows = run(0.05, 0.25, verbose=True, lag=lag)
    flips = sum(r['flipped'] for r in rows)
    acc_s = sum(r['accountability'] == 'Supported' for r in rows)
    print(f'\nDefault rule (5% relative, 0.25 pp absolute): {flips} of {len(rows)} claims flip; '
          f'{acc_s} Supported at claim date, {sum(r["currency"]=="Supported" for r in rows)} now.')
    agree = sum((r['gold'] in ('Supported', 'Refuted')) and (r['gold'] == r['accountability']) for r in rows)
    binary = sum(r['gold'] in ('Supported', 'Refuted') for r in rows)
    print(f'Accountability verdict agrees with the gold label on {agree} of {binary} claims with a binary gold label.')
    if not lag:
        with open(os.path.join(OUT, 'us_recheck.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)
    a, sa = c1430_calendar_2018(shift('2019-12-19', lag), 0.05, 0.25); b, sb = c1430_calendar_2018(NOW, 0.05, 0.25)
    print(f'Claim 1430 read as calendar 2018 instead (not used): {"S" if a else "R"} {sa} at the claim date; '
          f'{"S" if b else "R"} {sb} now.')
    if '--sensitivity' in sys.argv:
        print('\nSensitivity (relative tolerance for counts / absolute for rates):')
        for tc, tr in [(0.01, 0.05), (0.025, 0.10), (0.05, 0.25), (0.10, 0.50)]:
            rs = run(tc, tr, lag=lag)
            fl = [r['row'] for r in rs if r['flipped']]
            acc = sum(r['accountability'] == 'Supported' for r in rs)
            print(f'  {tc:.1%} / {tr:.2f} pp: {len(fl)} of {len(rs)} flip {fl}; {acc} Supported at the claim date')
