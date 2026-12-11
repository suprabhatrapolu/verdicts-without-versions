"""Section 4.2: how claims about statistics mark time, source, release status and precision.

Tags each claim with transparent regular-expression patterns:
  calendar  - a calendar anchor for the reference period (year, fiscal year, decade, month or quarter)
  relative  - an anchor relative to the time of utterance ('last year', 'now', 'so far', 'recent')
  event     - a closed anchor to a past event ('at independence', 'before the pandemic')
  open_span - an open-ended span that runs to the time of utterance ('since ...', 'under this government')
  source    - names or describes a data source ('according to', 'figures', 'survey', a statistical agency)
  status    - marks the status of a release ('provisional', 'preliminary', 'revised', 'latest', 'new figures')
  approx    - an approximator or bound attached to a number ('nearly', 'over', 'more than', 'about')
  compare   - a change, comparison, ranking or superlative (needs two values or a whole series)
A claim 'depends on the time of utterance' if it has no calendar anchor, or has a relative anchor or an
open-ended span. AVeriTeC tags were checked with the help of a language model (data/coded/claim_language_averitec.csv records
the corrections); other datasets are tagged automatically.

Usage: python3 13_claim_language.py [--list]"""
import os, re, sys, json, difflib, collections, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
I = re.I
MONTHS = r'(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)'
P = {
    'calendar': re.compile(r'\b(?:1[89]\d\d|20[0-3]\d)(?:s\b|\b)(?![,.]?\d)(?!\s*(?:jobs|people|persons|workers|cases|schools|kilomet|km|km2|deaths|votes|women|men|children|homes|houses|megawatts|mw)\b)'
                           r'|\bfy\s?\d{2,4}\b|\b(?:19|20)\d\d[-/–]\d\d\b|\b(?:first|second|third|fourth|last) quarter\b|\bq[1-4]\b|\b' + MONTHS + r'\s+(?:19|20)\d\d\b', I),
    'relative': re.compile(r'\b(?:last|this|next|past|previous|current|coming)\s+(?:\w+\s+)?(?:year|month|quarter|decade|week|financial year|fiscal year)s?\b'
                           r'|\b(?:today|now|currently|right now|at present|presently|so far|to date|as we speak|recent(?:ly)?|in recent (?:years|months)|these days|nowadays|at the moment)\b'
                           r'|\b(?:the )?(?:last|past)\s+(?:\w+\s+){0,2}(?:years|months|decades|quarters|weeks|days)\b'
                           r'|\b\d+\s+(?:years|months|decades)\s+ago\b|\bcurrent\s+(?:population|rate|level|figure|debt|deficit|unemployment|inflation)\b', I),
    'event': re.compile(r'\bat independence\b|\bbefore (?:the )?(?:[\w\'’-]+ ){0,3}(?:pandemic|crisis|war|recession|election)\b|\bbefore [\w\'’. -]{0,40}(?:took office|came (?:in)?to power|was elected)\b|\bunder (?:[\w\'’.-]+\s+){1,3}(?:presidency|administration|government|tenure)\b(?=.*\b(?:was|were|had|lost|grew|fell|presided)\b)', I),
    'open_span': re.compile(r'\bsince\b|\b(?:under|during)\s+(?:the\s+)?(?:[\w\'’.-]+\s+){0,6}(?:administration|government|term|tenure|presidency|watch|rule|leadership|regime|mayor|governor)\b'
                            r'|\bunder (?:mayor|governor|president|prime minister)\b|\b(?:took office|came (?:in)?to power|in office)\b', I),
    'source': re.compile(r'\baccording to\b|\b(?:data|figures|statistics|survey|census|report|records|estimates?)\b|\bnumbers (?:from|show|released|published)\b'
                         r'|\b(?:bureau|statistical|statistician|world bank|imf|international monetary fund|oecd|united nations|\bun\b|treasury|central bank|cbn|nbs|knbs|stats ?sa|statistics south africa|mospi|nso|bls|bea|ons|labou?r department|department of labou?r)\b', I),
    'status': re.compile(r'\b(?:provisional|preliminary|advance estimates?|flash estimates?|initial (?:estimates?|figures|data)|revised|revision|latest|new (?:numbers|figures|data|statistics|estimates)|updated (?:figures|data|numbers)|first estimates?|final (?:figures|estimates?|(?:job |jobs )?numbers)|(?:figures|data|numbers|statistics|estimates) (?:released|published)|released (?:today|yesterday|this (?:week|month)))\b', I),
    'approx': re.compile(r'\b(?:about|around|approximately|roughly|nearly|almost|close to|over|more than|less than|fewer than|under|at least|at most|up to|upwards of|some|exceeding|above|below|an estimated|estimated|in excess of)\s+(?:(?:\$|₦|n|ksh|kshs|r|rs\.?|£|€|us\$)\s?)?(?!(?:19|20)\d\d\b)(?:\d|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|half|a third|a quarter|double|triple|twice|a hundred|a million|a billion)'
                         r'|\ba hair higher\b|\balmost (?:double|triple|half)\b|\bover,\s*now,\s*\d|(?:more|less|over) than \$?\s?[a-z]{0,3}\d', I),
    'compare': re.compile(r'\b(?:highest|lowest|record|most|fewest|least|largest|smallest|biggest|best|worst|fastest|slowest|first time|ever|any (?:other )?year|\d+-year (?:high|low)|in \d+ years|in decades|in a decade)\b'
                          r'|\b(?:grew|grown|growth|grow|rose|risen|rise|increase[ds]?|increasing|fell|fallen|decline[ds]?|declining|drop(?:ped|s)?|doubled|tripled|halved|reduced|cut|up from|down from|higher than|lower than|more than|less than|compared|from [\w$₦.,%]+ (?:to|in) [\w$₦.,%]+|created|added|lost|gained|produces|decreased?|decreasing|went up|gone up|is up|is down|uptick|tripled?|budge|keep pace|than (?:any|most|the)|more \w+ than|less \w+ (?:\w+ )?than)\b', I),
}


def tag(text):
    t = {k: bool(p.search(str(text))) for k, p in P.items()}
    t['depends_on_utterance_time'] = ((not t['calendar']) and (not t['event'])) or t['relative'] or t['open_span']
    return t


def averitec_statements():
    a = pd.concat([pd.read_parquet(f'{D}/raw/averitec/train.parquet'), pd.read_parquet(f'{D}/raw/averitec/dev.parquet')]).reset_index(drop=True)
    codes = pd.read_csv(f'{D}/coded/averitec_official_stats_codes.csv')
    pos = sorted(codes[codes.official_statistic == 1].row)
    o = a.loc[pos].copy()
    norm = lambda t: re.sub(r'[^a-z0-9.% ]', '', str(t).lower()).replace('kenyan', 'kenya').strip()
    o['n'] = o.claim.apply(norm)
    keep = []
    for art, g in o.groupby(o.fact_checking_article.fillna('NA'), sort=False):
        reps = []
        for i in g.index:
            if not any(difflib.SequenceMatcher(None, o.at[j, 'n'], o.at[i, 'n']).ratio() >= 0.75 for j in reps):
                reps.append(i)
        keep += reps
    return o.loc[sorted(keep)]


def summarize(name, texts, overrides=None):
    rows = []
    for idx, t in texts.items():
        r = tag(t)
        if overrides is not None and idx in overrides.index:
            for k in P:
                if k in overrides.columns and pd.notna(overrides.at[idx, k]):
                    r[k] = bool(int(overrides.at[idx, k]))
            r['depends_on_utterance_time'] = ((not r['calendar']) and (not r['event'])) or r['relative'] or r['open_span']
            if 'depends_on_utterance_time' in overrides.columns and pd.notna(overrides.at[idx, 'depends_on_utterance_time']):
                r['depends_on_utterance_time'] = bool(int(overrides.at[idx, 'depends_on_utterance_time']))
        rows.append(dict(id=idx, **r))
    df = pd.DataFrame(rows)
    n = len(df)
    out = {k: (int(df[k].sum()), round(100 * df[k].mean())) for k in ['depends_on_utterance_time', 'calendar', 'event', 'relative', 'open_span', 'source', 'status', 'approx', 'compare']}
    print(f'{name} (n={n}): ' + '; '.join(f'{k} {v[0]} ({v[1]}%)' for k, v in out.items()))
    return df


if __name__ == '__main__':
    lex = json.load(open(f'{D}/lexicon.json'))
    PREV = re.compile('|'.join([v for k, v in lex.items() if k.startswith('prevalence')][0]), re.I)
    st = averitec_statements()
    ov_path = f'{D}/coded/claim_language_averitec.csv'
    ov = pd.read_csv(ov_path).set_index('row') if os.path.exists(ov_path) else None
    df = summarize('AVeriTeC official-statistics statements', st.claim, ov)
    if '--list' in sys.argv:
        for (idx, t), (_, r) in zip(st.claim.items(), df.iterrows()):
            flags = ''.join(k[0].upper() if r[k] else '.' for k in ['calendar', 'event', 'relative', 'open_span', 'source', 'status', 'approx', 'compare'])
            print(f'{idx:5d} {flags} {"DEP" if r["depends_on_utterance_time"] else "FIX"} | {t[:150]}')
    q = []
    for s in ['train', 'val', 'test']:
        q += json.load(open(f'{D}/raw/quantemp/{s}_claims_quantemp.json'))
    qt = pd.Series([x['claim'] for x in q])
    qt = qt[qt.str.contains(PREV) & qt.str.contains(r'\d')]
    summarize('QuanTemp economic-statistics claims', qt)
    lt = pd.concat([pd.read_json(f'{D}/raw/liar/{s}.jsonl', lines=True) for s in ['train', 'test']]).text.astype(str)
    summarize('LIAR economic-statistics claims', lt[lt.str.contains(PREV) & lt.str.contains(r'\d')])
    mt = pd.concat([pd.read_csv(f'{D}/raw/multifc/{s}.csv') for s in ['train', 'dev', 'test']]).claim.dropna().astype(str)
    summarize('MultiFC economic-statistics claims', mt[mt.str.contains(PREV) & mt.str.contains(r'\d')])
