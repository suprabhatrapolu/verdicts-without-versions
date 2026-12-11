"""Fetch WDI Database Archives (World Bank API source 57) vintages for GDP growth and GDP in current LCU, plus the current WDI (source 2)."""
import json, os, time, urllib.request, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'raw', 'wdi'); os.makedirs(OUT, exist_ok=True)
BASE = 'https://api.worldbank.org/v2'
def get(url, tries=4):
    for t in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(3 * (t + 1)); err = e
    raise err
# versions
d = get(f'{BASE}/sources/57/version?format=json&per_page=500')
versions = [v['id'] for v in d['source'][0]['concept'][0]['variable']]
json.dump(versions, open(f'{OUT}/versions.json', 'w'))
years = ';'.join(f'YR{y}' for y in range(2000, 2023))
series = sys.argv[1:] or ['NY.GDP.MKTP.KD.ZG', 'NY.GDP.MKTP.CN']
for s in series:
    for v in versions:
        if int(v[:4]) < 2001: continue
        f = f'{OUT}/{s}_{v}.json'
        if os.path.exists(f): continue
        rows = []; page = 1
        while True:
            url = f'{BASE}/sources/57/country/all/series/{s}/version/{v}/time/{years}?format=json&per_page=10000&page={page}'
            j = get(url)
            data = j.get('source', {}).get('data', []) if isinstance(j, dict) else []
            for r in data:
                var = {x['concept']: x['id'] for x in r['variable']}
                if r['value'] is not None:
                    rows.append([var['Country'], var['Time'], r['value']])
            if page >= int(j.get('pages', 1)): break
            page += 1
        json.dump(rows, open(f, 'w'))
        print(s, v, len(rows), flush=True)
        time.sleep(0.3)
    # current WDI
    f = f'{OUT}/{s}_current.json'
    if not os.path.exists(f):
        rows = []; page = 1
        while True:
            j = get(f'{BASE}/country/all/indicator/{s}?format=json&per_page=20000&date=2000:2022&page={page}')
            for r in j[1] or []:
                if r['value'] is not None: rows.append([r['countryiso3code'] or r['country']['id'], 'YR' + r['date'], r['value']])
            if page >= j[0]['pages']: break
            page += 1
        json.dump(rows, open(f, 'w')); print(s, 'current', len(rows))
# country metadata
f = f'{OUT}/countries.json'
if not os.path.exists(f):
    j = get(f'{BASE}/country?format=json&per_page=500')
    json.dump(j[1], open(f, 'w'))
print('done')
