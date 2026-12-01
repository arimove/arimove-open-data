# Ten winters of NYC heat and hot water complaints

10 winters (2016-17 to 2025-26) · 2,445,429 deduplicated complaints · 171,942 residential buildings · Snapshot 2026-11-16 · CC BY 4.0 / MIT

Analysis scripts, tidy derived tables, codebook, and charts behind [Ten winters of NYC heat and hot water complaints](https://arimove.com/nyc-heat-complaints), which also provides a ten-year complaint lookup for any NYC address. The core data pipeline uses Python 3 standard library only.

## Key findings

- **Record winter beyond what weather explains:** Winter 2025-26 logged **340,196** deduplicated complaints (**71.0** per heating degree day, up from **47.8** in 2016-17) across **38,292** complaining tax lots. That is **1.32x** the **257,177** expected given 2025-26 daily lows and the temperature response of the other nine winters ([`winters.csv`](derived/winters.csv)).
- **Concentration in repeat buildings:** Half of all apartments in non-NYCHA 3+ unit buildings (**50.1%**) sat in a complaining lot during 2025-26, yet only **17.5%** of those **171,942** lots logged any complaint. Just **1,279** lots (**0.7%** of 3+ unit lots) had 10+ complaints in each of the last five winters and accounted for **26.4%** of all 2025-26 complaints ([`building_size.csv`](derived/building_size.csv), [`results.json`](derived/results.json)).
- **Year-to-year persistence:** Across the last four consecutive winter pairs (2021-22 to 2025-26), a 3+ unit lot with **0** complaints had a **7.0%** chance of any complaint next winter and a **0.3%** chance of 10+. A lot with **50+** complaints had a **98.8%** chance of another complaint and a **90.6%** chance of 10+, a **302x** jump ([`persistence_by_count.csv`](derived/persistence_by_count.csv)).
- **Multiple apartments, not one caller:** Among the **1,113** lots with **50+** complaints in 2025-26, a median of **11** distinct named apartments filed (**89.9%** had 5 or more named apartments; **8.3%** had a single apartment filing over half of complaints) ([`apartments_by_band.csv`](derived/apartments_by_band.csv)).
- **The early-season cold effect:** On identical **35-44°F** nights, the first three cold days of a heat season drew a median of **2,078** complaints (**2.49x** that winter's own midwinter baseline at the same temperature), falling to **697** (**0.87x**) by cold day 41+. The single highest day in the ten-year record was **February 8, 2026** (**6,042** complaints at a **3°F** Central Park low) ([`cold_day_order.csv`](derived/cold_day_order.csv), [`daily_temp_complaints.csv`](derived/daily_temp_complaints.csv)).

Check any NYC building's ten-year complaint history and size-band percentile at [arimove.com/nyc-heat-complaints](https://arimove.com/nyc-heat-complaints).

## Charts

![NYC heat and hot water complaints across ten winters compared to weather-adjusted expectations](charts/ten_winters_trend.png)

![Next-winter complaint odds by prior-winter complaint band across 171,942 NYC residential buildings](charts/persistence_ladder.png)

![Daily heat complaints by Central Park low temperature and early-season cold day order](charts/october_effect_and_temp.png)

## Derived files and direct downloads

All CSV files are UTF-8 with Unix line endings (LF), zero nulls, and zero personally identifiable information or individual tax-lot identifiers.

| File | Shape | Description | Links |
|---|---|---|---|
| `derived/winters.csv` | 10 rows x 32 cols | Season totals, Central Park weather, PLUTO coverage, and weather-adjusted counterfactuals | [View](derived/winters.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv) |
| `derived/persistence_by_count.csv` | 14 rows x 11 cols | Next-winter complaint odds by prior-winter count band (`last_4_pairs` and `all_9_pairs`) | [View](derived/persistence_by_count.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/persistence_by_count.csv) |
| `derived/persistence_by_rate.csv` | 42 rows x 7 cols | Next-winter complaint odds by prior complaints-per-apartment band across 7 segments | [View](derived/persistence_by_rate.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/persistence_by_rate.csv) |
| `derived/temperature_bands.csv` | 13 rows x 6 cols | Daily complaint median and IQR by 5°F Central Park daily low band | [View](derived/temperature_bands.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/temperature_bands.csv) |
| `derived/cold_day_order.csv` | 5 rows x 6 cols | Complaints on 35-44°F days by ordinal cold-day rank within each season | [View](derived/cold_day_order.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/cold_day_order.csv) |
| `derived/daily_temp_complaints.csv` | 2,426 rows x 3 cols | Every non-gap heat-season day: Central Park daily low, citywide complaints, month | [View](derived/daily_temp_complaints.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/daily_temp_complaints.csv) |
| `derived/building_age.csv` | 8 rows x 10 cols | Winter 2025-26 and 3-year mean complaint rates by PLUTO construction era | [View](derived/building_age.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/building_age.csv) |
| `derived/building_size.csv` | 5 rows x 15 cols | Winter 2025-26 complaint concentration and rate percentiles by building size band | [View](derived/building_size.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/building_size.csv) |
| `derived/apartments_by_band.csv` | 18 rows x 15 cols | Distinct named apartments per complaining lot by complaint band (2023-24 to 2025-26) | [View](derived/apartments_by_band.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/apartments_by_band.csv) |
| `derived/this_season_2026.csv` | 7 rows x 5 cols | Early 2026-27 season (Oct 1 to Nov 15, 2026) repeat rates by 2025-26 band | [View](derived/this_season_2026.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/this_season_2026.csv) |
| `derived/codebook.csv` | 110 rows x 6 cols | Machine-readable schema covering every column across all 10 data CSVs | [View](derived/codebook.csv) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/codebook.csv) |
| `derived/results.json` | 47 top-level keys | Full nested JSON output produced by `analyze.py` (87 KB) | [View](derived/results.json) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/results.json) |
| `datapackage.json` | 12 resources | Frictionless Tabular Data Package v1 manifest with schemas, byte sizes, and SHA-256 hashes | [View](datapackage.json) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/datapackage.json) |
| `derived/SHA256SUMS` | 12 checksums | Sorted SHA-256 digests for every file in `derived/` | [View](derived/SHA256SUMS) · [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/SHA256SUMS) |

## Load in one line

**Python (pandas):**
```python
import pandas as pd
df = pd.read_csv("https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv")
```

**R (readr):**
```r
library(readr)
df <- read_csv("https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv")
```

**DuckDB:**
```bash
duckdb -c "SELECT season, complaints, complaints_per_hdd, weather_adjusted_ratio FROM read_csv('https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv');"
```

**curl:**
```bash
curl -sLO https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv
```

## Data dictionary

For full column-level definitions, types, units, and upstream sources across all **110** columns, see [`derived/codebook.csv`](derived/codebook.csv) and the Frictionless manifest [`datapackage.json`](datapackage.json).

| Table | Observation (1 row represents) | Primary key | Key columns and units |
|---|---|---|---|
| `winters.csv` | One NYC legal heat season (Oct 1 to May 31) | `season` (`winter_start_year`) | `complaints` (count), `hdd` (°F-days base 65°F), `complaints_per_hdd`, `weather_adjusted_expected`, `weather_adjusted_ratio`, `pct_lots_3plus_complaining` (%), `apartments_filing_50plus` (apartments) |
| `persistence_by_count.csv` | One prior-winter complaint count band within a pooling window | `(period, prior_complaints_band)` | `avg_lots_per_pair` (tax lots), `pct_any_next`, `pct_ge5_next`, `pct_ge10_next` (%), min/max pair bounds (%) |
| `persistence_by_rate.csv` | One prior complaints-per-apartment band within a building segment | `(segment, prior_rate_band)` | `lot_winters` (lot-winters), `pct_any_next`, `pct_ge_0_25_next`, `pct_ge_0_50_next` (%), `median_next_rate` (complaints/apartment) |
| `temperature_bands.csv` | One 5°F Central Park daily minimum temperature band | `low_temp_band_f` (`low_temp_key_f`) | `days` (days), `median_complaints`, `q1_complaints`, `q3_complaints` (complaints/day) |
| `cold_day_order.csv` | One ordinal cold-day rank band (`< 45°F`) restricted to 35-44°F days | `nth_cold_day_band` | `days` (days), `median_complaints`, `q1_complaints`, `q3_complaints` (complaints/day), `median_ratio_to_own_midwinter` (ratio) |
| `daily_temp_complaints.csv` | One non-gap heat-season day across the 10 winters (2,426 days) | Row index (unlabeled date order) | `daily_low_f` (°F), `complaints` (count), `month` (1-5, 10-12) |
| `building_age.csv` | One PLUTO construction era across non-NYCHA 3+ unit lots | `built_era` | `lots` (tax lots), `units` (apartments), `complaints_per_100_apts`, `complaints_per_100_apts_3yr_mean`, `pct_units_condo_coop` (%), `complaints_per_100_apts_excl_condo_coop` |
| `building_size.csv` | One PLUTO residential unit-count band across non-NYCHA 3+ unit lots | `unit_band` | `lots`, `units`, `complaints`, `complaints_per_100_apts`, `top10pct_lots_share_pct`, `top1pct_lots_share_pct` (%), `rate_p50`..`rate_p99` (complaints/apartment) |
| `apartments_by_band.csv` | One winter and lot-complaint band (post-Sep 2021 seasons 2023-24 to 2025-26) | `(season, complaint_band)` | `lots`, `median_distinct_apts`, `q1_distinct_apts`, `q3_distinct_apts`, `pct_lots_ge_5_apts` (%), `median_top_apt_share` (0-1), `pct_lots_one_apt_majority` (%) |
| `this_season_2026.csv` | One 2025-26 complaint band tracked through Nov 15, 2026 | `(through_date, prior_winter_complaints_band)` | `lots` (tax lots), `pct_any_so_far`, `pct_ge5_so_far` (%) |

**About `derived/results.json`:** Contains all **47** top-level keys written directly by `analyze.py`. Every CSV table above is deterministically exported from `results.json` by `export_csv.py`. `results.json` also preserves supplemental aggregates such as `rows`, `off_season_by_year`, `universe`, `gap_days`, `biggest_days`, `season_effect`, `by_hour`, `weekday_median_dec_feb`, `concentration`, `chronic`, `by_tenure`, `by_age_size`, `lookup`, `quirks`, `hpd_list`, and `recording_by_month`.

## Reproducing the analysis

The core pipeline (`fetch.py`, `load.py`, `analyze.py`, `export_csv.py`, and `tests/test_derived.py`) runs on **Python 3 standard library only**. Only the optional chart script (`render_charts.py`) requires `matplotlib`.

```bash
python3 -I heat-complaints/fetch.py                 # downloads about 460 MB into heat-complaints/raw/ (not committed)
python3 -I heat-complaints/analyze.py               # prints a report, writes heat-complaints/derived/results.json
python3 -I heat-complaints/export_csv.py --check    # verifies all CSVs, codebook.csv, datapackage.json, and SHA256SUMS
python3 -I heat-complaints/render_charts.py         # optional: regenerates PNG charts in heat-complaints/charts/ (matplotlib)
python3 -m unittest discover -s tests               # runs 17 stdlib validation tests
```

The committed snapshot was pulled on November 16, 2026 (`END = '2026-11-16'`). `fetch.py` accepts `--end YYYY-MM-DD`, `--raw-dir`, `--workers`, and an optional `SOCRATA_APP_TOKEN` environment variable (sent as `X-App-Token` on NYC Open Data requests only). Re-running at a later date will move numbers slightly because HPD updates its file daily.

To regenerate the CSV exports after modifying `results.json`, run `python3 -I heat-complaints/export_csv.py` without `--check`.

## Sources and exact queries

All Socrata queries go to `https://data.cityofnewyork.us/resource/<id>.csv`.

**Complaints**: Housing Maintenance Code Complaints and Problems, `ygpa-z7cr`. One request per calendar month from
2016-10 through 2026-11:

```
$select=complaint_id,problem_id,received_date,bbl,building_id,borough,apartment,unit_type,space_type,problem_code,problem_duplicate_flag,complaint_anonymous_flag
$where=major_category='HEAT/HOT WATER' AND received_date>='2016-10-01' AND received_date<'2016-11-01'
$order=problem_id&$limit=1000000
```

**Lots**: PLUTO, `64uk-42ks`, every lot with a residential unit, paged 50,000 at a time until a short page is returned:

```
$select=bbl,unitsres,unitstotal,yearbuilt,numfloors,numbldgs,bldgclass,ownername,landuse,borough
$where=unitsres>=1&$order=bbl
```

**HPD's building list**: Buildings Subject to HPD Jurisdiction, `kj4p-ruqc`, all rows, paged 50,000 at a time until a short page is returned.

**Weather**: NOAA NCEI daily summaries for Central Park:

```
https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2016-07-01&endDate=2026-11-16&dataTypes=TMIN,TMAX&units=standard&format=json
```

**The lookup on the page** runs this from the visitor's browser, then folds months into winters:

```
$select=date_trunc_ym(received_date) as m,count(distinct complaint_id) as n
$where=(bbl='<bbl>' OR (borough='<BOROUGH>' AND block=<block> AND house_number='<number>' AND street_name='<STREET>'))
       AND major_category='HEAT/HOT WATER' AND received_date>='2016-10-01'
$group=m
```

The address clause is there because about 2% of complaints carry a lot number that PLUTO no longer uses.

## Definitions

- **Complaint**: a distinct `complaint_id` with at least one problem row whose `major_category` is `HEAT/HOT WATER`.
  The file has one row per problem; 2,470,814 rows collapse to 2,445,429 complaints (2,272,520, or ~2.3M, across the
  ten full winters, plus 124,797 off-season in Jun-Sep and 48,112 from Oct 1-Nov 15, 2026).
- **Winter**: October 1 through May 31, the legal heat season, keyed by the year it starts. "Last winter" is
  October 1, 2025 through May 31, 2026. June through September complaints are dropped.
- **Building**: the tax lot (`bbl`). Complaints with a missing or malformed `bbl` count in citywide totals only.
- **Apartments in a building**: PLUTO `unitsres`.
- **The list of buildings**: PLUTO lots with `unitsres >= 3`, excluding lots whose `ownername` contains
  "HOUSING AUTHORITY" or starts with "NYCHA" (171,942 lots). Condos are lots with a building class starting `R`;
  co-ops are classes `C6`, `C8`, `D0`, `D4`.
- **Distinct apartments**: the `apartment` field upper-cased, stripped of punctuation, a leading APT/UNIT and
  leading zeros. `BLDG` and blanks name no apartment.
- **Heating degree days**: for each day, `max(0, 65 - (TMAX + TMIN) / 2)`, summed over the winter.
- **Cold day**: a day with a low under 45°F. The nth cold day is counted from October 1 of that season.
- **Gap days**: days from November through March with fewer than 60 complaints. There are six, all the last Sunday
  of a year or the day after, 2017 to 2021. They are dropped from per-day statistics and kept in winter totals.
- **Year-to-year figures**: for each pair of consecutive winters, lots in the building list are grouped by complaints
  in the first winter and tallied in the second. Unless noted, figures pool the four latest pairs (2021-22 to 2025-26).
- **Weather-only change**: mean complaints per day by 5°F band of the daily low, split into October-November and the
  rest, taken from winters 2022-23 to 2024-25, then applied to the daily lows of 2024-25 and 2025-26.

## Known problems with the data

- A complaint is a report to 311, not a measurement. One apartment filed 2,399 last winter.
- Public housing is absent. NYCHA tenants report to NYCHA.
- In September 2021 anonymous complaints stopped carrying apartment numbers and the building-wide share rose from
  about 50% to about 65%. Apartment counts use winters after the change only.
- Before 2014 the category was `HEATING`. The ten winters used here are all after the rename.
- About 2% of complaints do not match a PLUTO lot with residential units, and 0.3% have no usable `bbl`.
- A lot can hold several buildings. `building_id` would be finer, but unit counts and the address lookup are per lot.

## Files and licensing

- `fetch.py`, `load.py`, `analyze.py`, `export_csv.py`, `render_charts.py`: licensed under the [MIT License](../LICENSE)
- `derived/` (10 tidy CSVs, `codebook.csv`, `results.json`, `SHA256SUMS`), `datapackage.json`, and `charts/` (3 PNG figures): licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (see [LICENSE-DATA](../LICENSE-DATA))
- `raw/`: downloaded source files, ignored by git

## How to cite

See [`../CITATION.cff`](../CITATION.cff) for machine-readable citation metadata (also available via GitHub's "Cite this repository" button), or cite as:

> Arimove. (2026). *Ten winters of NYC heat and hot water complaints (2016-17 to 2025-26)* [Data set]. In *Arimove Open Data: NYC Housing Datasets* (Version 2026.11.16). GitHub. https://github.com/arimove/arimove-open-data/tree/main/heat-complaints

When reusing these tables, please also credit the underlying public sources: NYC HPD (`ygpa-z7cr`, `kj4p-ruqc`), NYC DCP PLUTO (`64uk-42ks`), and NOAA NCEI Central Park (`USW00094728`).

## Disclaimers

- **Informational only, not legal or real-estate advice.** All scripts and derived figures are provided "as is" without warranty of accuracy, completeness, or fitness for any purpose. Arimove is not a real estate broker or law firm.
- **Complaints are not verified violations.** A 311/HPD heat or hot water complaint is an unverified report filed by a resident or caller, not an HPD inspection finding, code violation, or legal determination of landlord fault.
- **Sources and non-endorsement.** Derived from public datasets published via [NYC Open Data](https://opendata.cityofnewyork.us/) (NYC HPD and NYC Department of City Planning PLUTO, subject to NYC.gov / NYC Open Data Terms of Use; submitting agencies remain the authoritative source and update data continuously) and daily weather summaries from [NOAA NCEI](https://www.ncei.noaa.gov/) (U.S. federal public domain, 17 U.S.C. § 105). Arimove is independent and is not affiliated with, sponsored by, or endorsed by the City of New York, HPD, DCP, or NOAA.
