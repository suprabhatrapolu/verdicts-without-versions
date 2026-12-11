"""Figure 1: two claims checked against a moving record.
(a) US real GDP growth in 2018 by vintage, on the measure the speaker used (Q4/Q4) and the annual average.
(b) Kenya's real GDP growth in 2018 as published over time: the estimate for the year available before
    the claim (6.0%, National Treasury budget policy statement, as reported in Africa Check's fact-check;
    the bureau's quarterly estimates for the first three quarters were 5.8%, 6.2% and 6.0%), the Economic
    Survey, and the World Bank's database (WDI archive editions).
Shaded bands: the claim's value plus or minus the 0.25-point tolerance for rates (Section 4.1)."""
import os, json, datetime as dt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'figures'); os.makedirs(OUT, exist_ok=True)
D = lambda s: dt.date.fromisoformat(s)
END = D('2026-12-04')

# (a) Values from 02_gdp_vintages.py (vintage in force on the dates of Table 1)
us_dates = ['2019-03-20', '2019-03-29', '2019-07-27', '2020-08-01', '2021-07-31', '2022-10-01', '2023-09-29']
q4 = [3.08, 2.97, 2.52, 2.48, 2.32, 2.31, 2.13]
ann = [2.88, 2.86, 2.93, 3.00, 2.92, 2.95, 2.97]

# (b) Kenya: WDI archive editions (06_wdi_fetch.py), the estimate for the year before the claim, and the Economic Survey
W = os.path.join(HERE, '..', 'data', 'raw', 'wdi')
versions = sorted(v for v in json.load(open(os.path.join(W, 'versions.json'))) if int(v[:4]) >= 2019)
wdi = []
for v in versions:
    f = os.path.join(W, f'NY.GDP.MKTP.KD.ZG_{v}.json')
    if not os.path.exists(f):
        continue
    val = [r[2] for r in json.load(open(f)) if r[0] in ('KEN', 'Kenya') and r[1] == 'YR2018']
    if val:
        wdi.append((D(f'{v[:4]}-{v[4:6]}-01'), val[0]))

plt.rcParams.update({'font.size': 7.5, 'font.family': 'serif', 'axes.linewidth': 0.6})
fig, axes = plt.subplots(1, 2, figsize=(5.3, 2.45))  # 384pt text width

ax = axes[0]
xs = [D(d) for d in us_dates] + [END]
ax.axhspan(3.1 - 0.25, 3.1 + 0.25, color='0.88', lw=0)
ax.axhline(3.1, color='0.5', lw=0.6, ls=':')
ax.step(xs, q4 + [q4[-1]], where='post', color='black', lw=1.3, label='Q4 over Q4 (speaker)')
ax.step(xs, ann + [ann[-1]], where='post', color='black', lw=1.0, ls='--', label='Annual average')
ax.axvline(D('2019-03-20'), color='black', lw=0.6)
ax.text(D('2019-04-20'), 3.42, 'claim\n20 Mar 2019', fontsize=6.3, va='top')
ax.text(D('2023-01-01'), 3.38, '"3.1%" $\\pm$0.25', fontsize=6.3, color='0.3')
ax.set_ylim(1.9, 3.5)
ax.set_ylabel('Growth in 2018 (%)')
ax.set_title('(a) US real GDP, by vintage', fontsize=7.5, loc='left')
ax.legend(frameon=False, fontsize=6.3, loc='center right', bbox_to_anchor=(1.02, 0.42))

ax = axes[1]
ax.axhspan(6.1 - 0.25, 6.1 + 0.25, color='0.88', lw=0)
ax.axhline(6.1, color='0.5', lw=0.6, ls=':')
wx = [d for d, _ in wdi] + [END]; wy = [v for _, v in wdi]
ax.step(wx, wy + [wy[-1]], where='post', color='black', lw=1.3, label='World Bank database')
ax.plot([D('2019-02-15')], [6.0], marker='o', ms=4, color='black', ls='none', label='Estimate before the claim')
ax.plot([D('2019-04-25')], [6.3], marker='s', ms=4, mfc='white', color='black', ls='none', label='Economic Survey')
ax.axvline(D('2019-04-04'), color='black', lw=0.6)
ax.text(D('2019-05-10'), 6.88, 'claim\n4 Apr 2019', fontsize=6.3, va='top')
ax.annotate('5.65%: the figure in\nthe Refuted annotation', xy=(D('2022-07-01'), 5.66), xytext=(D('2022-11-01'), 6.5),
            fontsize=6.3, ha='left', va='bottom', arrowprops=dict(arrowstyle='->', lw=0.6))
ax.set_ylim(4.9, 6.95)
ax.set_title('(b) Kenya real GDP, as published', fontsize=7.5, loc='left')
ax.legend(frameon=False, fontsize=6.3, loc='lower left', bbox_to_anchor=(-0.01, -0.01))

for ax in axes:
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.set_xlim(D('2018-10-01'), END)
    ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
    ax.set_xlabel('Date of the record', fontsize=7)
fig.tight_layout(w_pad=1.5)
fig.savefig(os.path.join(OUT, 'figure1.pdf'))
fig.savefig(os.path.join(OUT, 'figure1.png'), dpi=200)
print('saved', [(d.isoformat(), round(v, 2)) for d, v in wdi if d.year in (2019, 2021, 2022)][:8])
