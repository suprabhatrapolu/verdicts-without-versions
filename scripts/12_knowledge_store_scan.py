"""Section 3.2: scan AVeriTeC knowledge-store files for the figures a retriever would find.
Usage: python3 12_knowledge_store_scan.py kenya|gdp|jobs"""
import json, re, sys, os, collections
from urllib.parse import urlparse

KS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'raw', 'knowledge_store')
mode = sys.argv[1]
files = {'kenya': ['2304', '2314', '2340', '2351', '2369', '2370'], 'gdp': ['2448'], 'jobs': ['2414']}[mode]


def host(u):
    m = re.search(r'web\.archive\.org/web/\d+[a-z_]*/(https?://)?(.*)', u)
    if m:
        u = 'http://' + m.group(2)
    h = urlparse(u).netloc.lower()
    return h[4:] if h.startswith('www.') else h


def sentences(rec):
    t = rec.get('url2text')
    if isinstance(t, str):
        try:
            t = json.loads(t)
        except Exception:
            t = [t]
    return t or []


pages = {}
for cid in files:
    with open(f'{KS}/{cid}.json') as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except Exception:
                continue
            u = r.get('url', '')
            if u in pages:
                continue
            pages[u] = (r.get('type'), r.get('query'), sentences(r))
print('distinct pages', len(pages))

if mode == 'kenya':
    pat = re.compile(r'(?i)(kenya\w*|economy|gdp)[^.]{0,120}\b(grew|growth|expanded|expand|grow)\b[^.]{0,120}?(\d\.\d+)\s*(%|per\s?cent|percent)[^.]{0,80}2018|2018[^.]{0,120}\b(grew|growth|expanded|grow)\b[^.]{0,80}?(\d\.\d+)\s*(%|per\s?cent|percent)')
elif mode == 'gdp':
    pat = re.compile(r'(?i)2018[^.]{0,160}?(grew|growth|grow|increase|rose|expanded)[^.]{0,80}?(\d\.\d+)\s*(%|per\s?cent|percent)|(grew|growth|grow|rose|expanded)[^.]{0,80}?(\d\.\d+)\s*(%|per\s?cent|percent)[^.]{0,80}2018')
else:
    pat = re.compile(r'(?i)(\d\.\d+|\d{1,2})\s*million\s+(new\s+)?jobs[^.]{0,160}(election|since|inaugurat|took office|2016|2017)')

hits = collections.defaultdict(list)
for u, (typ, q, sents) in pages.items():
    for s in sents:
        if not isinstance(s, str) or len(s) > 2000:
            continue
        if mode == 'kenya' and 'kenya' not in s.lower() and 'kenya' not in u.lower():
            continue
        if pat.search(s):
            hits[u].append(s.strip()[:300])
print('pages with matching sentences', len(hits))
fig = collections.Counter()
for u, ss in sorted(hits.items(), key=lambda x: host(x[0])):
    print('\n##', host(u), '|', pages[u][0], '|', u[:160])
    for s in ss[:4]:
        print('   -', s)
