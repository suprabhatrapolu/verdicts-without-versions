# Verdicts Without Versions: replication materials

Code and data for "Verdicts Without Versions: The Ethics of Checking Claims Against a Moving Record" (Suprabhat Rapolu), a position paper submitted to *Computational Linguistics*, Special Issue on Ethics in NLP and CL.

Every number in the paper can be reproduced with the scripts below. Expected outputs are noted next to each script.

## Contents

- `data/alfred/`: ALFRED vintages (Federal Reserve Bank of St. Louis) of the US series used in the paper. Scripts refetch any missing file from `https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=SERIES&vintage_date=YYYY-MM-DD`.
- `data/raw/wdi/`: WDI Database Archives extracts for real GDP growth (World Bank API source 57) and the current WDI (source 2). World Bank data are licensed CC BY 4.0.
- `data/raw/wb_countries_fy2027.json`: World Bank country metadata, including the income classification for fiscal year 2027.
- `data/lexicon.json`: the two lexicons. `prevalence_lexicon` is used for LIAR, MultiFC and QuanTemp (Section 3.4); `averitec_lexicon` selects the 219 candidate AVeriTeC claims (Section 3.5).
- `data/coded/averitec_official_stats_codes.csv`: codes for the 219 candidate claims. `row` indexes AVeriTeC train and dev concatenated in that order; `official_statistic` is 1 when the verdict turns on a statistical aggregate that statistical agencies or international statistical bodies publish and revise. Claim texts are not redistributed; scripts join the codes to the public data.
- `data/coded/second_coding_219.csv`: the first coding (as in `averitec_official_stats_codes.csv`) and an independent second coding of the same 219 claims, made from the written rule without sight of the first codes. Row identifiers and codes only.
- `data/coded/recall_sample_codes.csv`: codes for the two random samples used to estimate the lexicon's recall (seed 20261207).
- `data/coded/claim_language_averitec.csv`: corrections to the automatic linguistic tags for 9 of the 90 AVeriTeC statements (Section 4.2).
- `data/derived/`: outputs of the scripts (US re-check, Table 2 with confidence intervals, WDI first-versus-current pairs).
- `schema/verdict_record.schema.json`: JSON Schema for the minimal verdict record of Section 6.1, with the paper's two worked examples in `schema/examples.json`.
- `figures/`: Figure 1.

## Scripts

| Script | Paper | Output |
|---|---|---|
| `00_download.sh` | | Downloads AVeriTeC, LIAR, MultiFC (Hugging Face Hub) and QuanTemp (GitHub) into `data/raw/` |
| `01_payroll_revisions.py` | Section 2.1 | Median revision 60k; 60% at 50k or more; 27% at 100k or more; 19% beyond 122k |
| `02_gdp_vintages.py` | Table 1 | 2018 GDP growth on both measures in eight vintages, with verdicts and sensitivity |
| `03_averitec_official_stats.py` | Section 3.5 | 131 annotations, 90 statements; labels; income-group shares; fact-checkers; recall estimate |
| `04_lexicon_other.py` | Section 3.4 | LIAR 6.7%, MultiFC 3.6%, QuanTemp 6.0% |
| `05_kenya_vintages.py` | Sections 1, 2.2 and 3.5, Figure 1b | Kenya 2018 growth in each WDI edition: 6.32% (June 2019), 5.63% (December 2021), 5.65% (July 2022). Mean change in Kenya's growth rates for 2010-2019 between the September and December 2021 editions: -0.82 points a year |
| `06_wdi_fetch.py` | Section 2.2 | Downloads WDI archive editions (already included) |
| `07_wdi_growth_revisions.py` | Table 2 | First-published versus current growth by region and income group |
| `08_us_recheck.py` | Table 4, Section 4.1 | 18 US claims; 10 Supported at the claim date, 2 of them flip; agreement with the gold label on 14 of 14 binary-labelled claims. `--sensitivity` repeats under the four tolerance pairs (2 flips under each). `--lag 1` repeats with a one-day availability lag (no verdict changes) |
| `09_wdi_table2_ci.py` | Table 2 | Shares at 0.25, 0.5 and 1 point with country-bootstrap confidence intervals |
| `10_figure1.py` | Figure 1 | `figures/figure1.pdf` |
| `13_claim_language.py` | Section 4.2, Table 5 | Time, source, release-status, precision and comparison tags for AVeriTeC (checked), QuanTemp, LIAR and MultiFC; `--list` prints each AVeriTeC statement with its tags |
| `14_intercoder_agreement.py` | Section 3.5, Section 7 | Agreement between the two codings of the 219 AVeriTeC claims (observed agreement, Cohen's kappa, disagreements) |
| `11_knowledge_store_extract.py`, `12_knowledge_store_scan.py` | Section 3.2 | Extracts single claims from the AVeriTeC shared-task knowledge store by HTTP range requests, then lists the growth figures its pages contain |

```
bash scripts/00_download.sh
for s in 01_payroll_revisions 02_gdp_vintages 03_averitec_official_stats 04_lexicon_other 05_kenya_vintages 07_wdi_growth_revisions 09_wdi_table2_ci 10_figure1 13_claim_language 14_intercoder_agreement; do python3 scripts/$s.py; done
python3 scripts/08_us_recheck.py --sensitivity
python3 scripts/08_us_recheck.py --sensitivity --lag 1
python3 scripts/11_knowledge_store_extract.py 2304 2314 2340 2351 2369 2370 && python3 scripts/12_knowledge_store_scan.py kenya
```

Requires Python 3 with pandas, pyarrow and matplotlib, and curl and git.

## Verdict rule

Levels, counts and changes: a figure q supports a stated value q* if |q - q*| <= 0.05 |q*|. Rates: absolute tolerance of 0.25 percentage points. Rankings, comparisons and thresholds are checked as stated; a compound claim is supported only if every part is. Sensitivity pairs: 1%/0.05, 2.5%/0.10, 5%/0.25, 10%/0.50.

## Reading of ambiguous US claims (Table 4)

Where a claim's measure or reference period is ambiguous, the re-check follows the AVeriTeC annotators' own evidence (for example, claims 2512 and 2721 count jobs from January 2017). The one exception is claim 1430, "Real wages went up last year 1.1%" (19 December 2019). The annotation's question reads the period as 2018, but the fact-check the claim was drawn from (PolitiFact, 20 December 2019) and the BLS Real Earnings release it cites (11 December 2019) give the twelve months to November 2019: real average hourly earnings of all private employees. The re-check uses that period (1.07% at the claim date, 1.16% in the vintage of 4 December 2026; Supported on both dates). The script also prints the calendar-2018 reading (1.37% and 1.46%; Refuted on both dates).

One other reading is open to doubt. Claim 2731 (5 February 2019) says that African-American, Hispanic-American and Asian-American unemployment "have all reached their lowest levels ever recorded". The re-check follows the annotators, who read it as the rates at the time of the speech (January 2019): Refuted. Read as lows reached at any point before the speech, it holds: in the vintages of 4 February 2019 all three series (LNS14000006, LNS14000009, LNU04032183) reached their lowest values in 2018.

The Kenyan example's source texts (the speech, Africa Check's fact-check and its rating) are cited in the paper; QuanTemp's copy of the same fact-check carries Africa Check's original rating (`label_original`: `mostly-correct`).

## Coding rule (AVeriTeC)

Coded 1: national accounts (GDP, growth, sector shares), labour-market figures (employment, unemployment, payrolls), prices and inflation, wage and income aggregates, poverty, population and census figures, trade and the balance of payments, and public debt and debt service.
Coded 0: budget allocations, programme outputs, projections and model estimates, administrative counts, legal or policy facts, and other claims.
Procedure: a language model (Claude) applied the rule to each claim. A second coder then coded the same claims independently (`data/coded/second_coding_219.csv`).

## Licences

Code: MIT (see `LICENSE`). AVeriTeC and QuanTemp are distributed by their authors under CC BY-NC 4.0; this repository redistributes only row identifiers and codes derived from AVeriTeC, and QuanTemp is downloaded from its source. World Bank data: CC BY 4.0. ALFRED data are published by the Federal Reserve Bank of St. Louis from Bureau of Labor Statistics and Bureau of Economic Analysis releases.

## Citation

See `CITATION.cff`.
