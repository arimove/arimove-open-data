# Ten winters of NYC heat and hot water complaints

`2016-17 to 2025-26` · `2,445,429 deduplicated complaints` · `171,942 buildings` · `Snapshot: Nov 16, 2026` · `MIT / CC BY 4.0`

## Why this dataset exists

If you are renting in New York City or reporting on winter heating failures, raw HPD 311 logs are tricky to interpret on their own. One complaint can generate multiple rows, ~2% of records point to retired tax-lot IDs, six late-December outage days have near-zero intake, and a September 2021 rule change altered how anonymous apartment numbers are recorded.

This folder cleans ten winters of HPD heat and hot water complaints (`ygpa-z7cr`), joins them to residential building records from PLUTO (`64uk-42ks`) and daily Central Park temperatures from NOAA (`USW00094728`), and answers four practical questions:

1. Are heat complaints climbing faster than cold weather explains?
2. Does a building's heat record last winter predict this winter?
3. Are high-complaint buildings driven by one persistent caller or many apartments?
4. Why do the first cold nights of October and November trigger far more complaints than identical temperatures in January?

Use the flat CSVs below for your own analysis or reporting, or look up any individual NYC street address at [arimove.com/nyc-heat-complaints](https://arimove.com/nyc-heat-complaints).

## What the data shows

| Finding | Figure | Table |
| --- | --- | --- |
| 2025-26 winter total (10-year record) | 340,196 complaints (71.0/HDD; 1.32x weather-expected 257,177) | [`winters.csv`](derived/winters.csv) |
| Next-winter repeat rate (50+ complaints vs. 0) | 90.6% hit 10+ again vs. 0.3% (98.8% vs. 7.0% for any complaint) | [`persistence_by_count.csv`](derived/persistence_by_count.csv) |
| Chronic 5-winter repeat buildings (10+ each year) | 1,279 lots (0.7% of 3+ unit lots) filed 26.4% of 2025-26 complaints | [`results.json`](derived/results.json) |
| Multiple units, not one caller (50+ band, 2025-26) | Median 11 distinct apartments named; 89.9% had 5+ apartments | [`apartments_by_band.csv`](derived/apartments_by_band.csv) |
| Early-season boiler startup effect (same 35-44°F low) | 2,078 median complaints on cold days 1-3 (2.49x midwinter) vs. 697 on days 41+ | [`cold_day_order.csv`](derived/cold_day_order.csv) |
| Single highest day in ten winters | 6,042 complaints on Feb 8, 2026 (3°F low at Central Park) | [`daily_temp_complaints.csv`](derived/daily_temp_complaints.csv) |

![NYC heat and hot water complaints across ten winters compared to weather-adjusted expectations](charts/ten_winters_trend.png)

Last winter's 340,196 complaints were not just colder weather. Across 171,942 non-NYCHA buildings with three or more units, the same repeat buildings drive the bulk of calls year after year:

![Next-winter complaint odds by prior-winter complaint band across 171,942 NYC residential buildings](charts/persistence_ladder.png)

Even on identical 35-44°F nights, the first three cold days of a season draw 2.5x as many complaints as midwinter:

![Daily heat complaints by Central Park low temperature and early-season cold day order](charts/october_effect_and_temp.png)

## Data files and schema

Every CSV in `derived/` is UTF-8 (LF), flat, GitHub-previewable, and contains only citywide or band-level aggregates (zero PII, zero individual tax-lot BBLs, and zero street addresses). Full column definitions, types, units, and sources for all 110 columns live in [`derived/codebook.csv`](derived/codebook.csv) and the Frictionless manifest [`datapackage.json`](datapackage.json).

| File | Shape | 1 row represents | Key columns & units | Download |
| --- | --- | --- | --- | --- |
| [`winters.csv`](derived/winters.csv) | 10 x 32 | One heat season (Oct-May) | `season`, `complaints`, `hdd` (°F-days), `complaints_per_hdd`, `weather_adjusted_expected`, `weather_adjusted_ratio` | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv) |
| [`persistence_by_count.csv`](derived/persistence_by_count.csv) | 14 x 11 | One prior-winter count band (`last_4_pairs`, `all_9_pairs`) | `prior_complaints_band`, `avg_lots_per_pair`, `pct_any_next`, `pct_ge5_next`, `pct_ge10_next` (%) | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/persistence_by_count.csv) |
| [`persistence_by_rate.csv`](derived/persistence_by_rate.csv) | 42 x 7 | One prior complaints-per-unit band by size segment | `segment`, `prior_rate_band`, `lot_winters`, `pct_any_next`, `pct_ge_0_25_next`, `pct_ge_0_50_next` (%) | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/persistence_by_rate.csv) |
| [`temperature_bands.csv`](derived/temperature_bands.csv) | 13 x 6 | One 5°F Central Park daily low band | `low_temp_band_f`, `days`, `median_complaints`, `q1_complaints`, `q3_complaints` | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/temperature_bands.csv) |
| [`cold_day_order.csv`](derived/cold_day_order.csv) | 5 x 6 | One cold-day rank band (`<45°F`) on 35-44°F nights | `nth_cold_day_band`, `days`, `median_complaints`, `median_ratio_to_own_midwinter` | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/cold_day_order.csv) |
| [`daily_temp_complaints.csv`](derived/daily_temp_complaints.csv) | 2,426 x 3 | One non-gap heat-season day across 10 winters | `daily_low_f` (°F), `complaints`, `month` (1-5, 10-12) | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/daily_temp_complaints.csv) |
| [`building_age.csv`](derived/building_age.csv) | 8 x 10 | One PLUTO construction era (3+ unit non-NYCHA) | `built_era`, `lots`, `units`, `complaints_per_100_apts`, `complaints_per_100_apts_excl_condo_coop` | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/building_age.csv) |
| [`building_size.csv`](derived/building_size.csv) | 5 x 15 | One PLUTO residential unit-count band | `unit_band`, `lots`, `units`, `complaints_per_100_apts`, `top10pct_lots_share_pct`, `rate_p50`..`rate_p99` | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/building_size.csv) |
| [`apartments_by_band.csv`](derived/apartments_by_band.csv) | 18 x 15 | One winter x complaint band (2023-24 to 2025-26) | `season`, `complaint_band`, `lots`, `median_distinct_apts`, `pct_lots_ge_5_apts`, `pct_lots_one_apt_majority` | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/apartments_by_band.csv) |
| [`this_season_2026.csv`](derived/this_season_2026.csv) | 7 x 5 | One 2025-26 band tracked Oct 1 to Nov 15, 2026 | `through_date`, `prior_winter_complaints_band`, `lots`, `pct_any_so_far`, `pct_ge5_so_far` (%) | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/this_season_2026.csv) |
| [`codebook.csv`](derived/codebook.csv) | 110 x 6 | One column definition across all 10 data CSVs | `file`, `column`, `type`, `unit`, `description`, `source` | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/codebook.csv) |
| [`results.json`](derived/results.json) | 47 keys | Full nested JSON written by `analyze.py` (87 KB) | All 10 tables above plus `rows`, `universe`, `gap_days`, `biggest_days`, `by_hour`, `chronic`, `by_tenure`, `lookup`, `quirks` | [Raw](https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/results.json) |

Integrity & package metadata: [`datapackage.json`](datapackage.json) · [`derived/SHA256SUMS`](derived/SHA256SUMS)

## Load directly

```python
# Python (pandas)
import pandas as pd
url = "https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv"
df = pd.read_csv(url)
```

```bash
# DuckDB (zero clone)
duckdb -c "SELECT season, complaints, complaints_per_hdd, weather_adjusted_ratio FROM read_csv('https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv');"
```

## Reproducing from raw data

Core scripts (`fetch.py`, `load.py`, `analyze.py`, `export_csv.py`, and `tests/test_derived.py`) use Python 3 standard library only. Only optional `render_charts.py` uses `matplotlib`.

```bash
python3 -I heat-complaints/fetch.py                 # downloads ~460 MB into heat-complaints/raw/ (gitignored)
python3 -I heat-complaints/analyze.py               # writes heat-complaints/derived/results.json
python3 -I heat-complaints/export_csv.py --check    # verifies CSVs, codebook.csv, datapackage.json, SHA256SUMS
python3 -I heat-complaints/render_charts.py         # optional: regenerates charts/ PNGs (matplotlib)
python3 -m unittest discover -s tests               # runs 17 stdlib validation checks
```

The committed snapshot runs through November 16, 2026 (`END = '2026-11-16'`). `fetch.py` supports `--end YYYY-MM-DD`, `--raw-dir`, `--workers`, and an optional `SOCRATA_APP_TOKEN` env var (sent as `X-App-Token` to NYC Open Data only). Numbers will shift slightly on later pulls because HPD updates its dataset daily.

## Definitions and known limitations

- **Complaint:** Distinct `complaint_id` with at least one `HEAT/HOT WATER` problem row. Across Oct 1, 2016 to Nov 15, 2026, 2,470,814 problem rows collapse to 2,445,429 complaints: 2,272,520 (~2.3M) in the ten full winters, 124,797 off-season (Jun-Sep), and 48,112 from Oct 1 to Nov 15, 2026.
- **Winter:** October 1 through May 31 (NYC legal heat season), keyed by start year (`2025` = `2025-26`). June through September complaints are excluded from winter totals.
- **Building universe:** PLUTO tax lots (`bbl`) with `unitsres >= 3`, excluding lots whose `ownername` contains `"HOUSING AUTHORITY"` or starts with `"NYCHA"` (171,942 lots). Condos are building class `R*`; co-ops are `C6`, `C8`, `D0`, `D4`.
- **Distinct apartments:** Upper-cased `apartment` values stripped of punctuation, `APT`/`UNIT` prefixes, and leading zeros (`BLDG` and blanks count as unnamed). Because HPD stopped attaching apartment numbers to anonymous complaints in September 2021 (lifting the building-wide share from ~50% to ~65%), apartment counts use post-2021 winters only.
- **Weather & cold days:** Central Park daily `TMAX`/`TMIN` from NOAA (`USW00094728`). Heating degree days = `max(0, 65 - (TMAX + TMIN) / 2)`. A cold day has `TMIN < 45°F`, numbered from October 1. Six intake-outage gap days (Nov-Mar days with `< 60` complaints, all late-December 2017-2021) are excluded from per-day stats and kept in winter totals.
- **What complaints cannot tell you:** A 311 complaint is a caller report, not a thermometer reading or verified HPD violation (one apartment filed 2,399 complaints last winter). NYCHA tenants report to NYCHA rather than HPD. About 2% of complaints do not match a current PLUTO residential lot (0.3% lack a usable `bbl`), and a single tax lot can contain multiple buildings.

<details>
<summary><strong>Exact upstream sources and Socrata / NOAA queries</strong></summary>

All NYC Open Data queries target `https://data.cityofnewyork.us/resource/<id>.csv`.

**1. Complaints (`ygpa-z7cr`):** Housing Maintenance Code Complaints and Problems, queried monthly from 2016-10 through 2026-11:
```sql
$select=complaint_id,problem_id,received_date,bbl,building_id,borough,apartment,unit_type,space_type,problem_code,problem_duplicate_flag,complaint_anonymous_flag
$where=major_category='HEAT/HOT WATER' AND received_date>='2016-10-01' AND received_date<'2016-11-01'
$order=problem_id&$limit=1000000
```

**2. Tax lots (`64uk-42ks`):** PLUTO, all residential lots, paged 50,000 rows at a time until a short page is returned:
```sql
$select=bbl,unitsres,unitstotal,yearbuilt,numfloors,numbldgs,bldgclass,ownername,landuse,borough
$where=unitsres>=1&$order=bbl
```

**3. HPD registered buildings (`kj4p-ruqc`):** Buildings Subject to HPD Jurisdiction, all rows, paged 50,000 at a time.

**4. Daily weather (NOAA NCEI):** Central Park station `USW00094728`:
```text
https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2016-07-01&endDate=2026-11-16&dataTypes=TMIN,TMAX&units=standard&format=json
```

**5. Live browser address lookup query (on `arimove.com/nyc-heat-complaints`):**
```sql
$select=date_trunc_ym(received_date) as m,count(distinct complaint_id) as n
$where=(bbl='<bbl>' OR (borough='<BOROUGH>' AND block=<block> AND house_number='<number>' AND street_name='<STREET>'))
       AND major_category='HEAT/HOT WATER' AND received_date>='2016-10-01'
$group=m
```
*(The address fallback captures the ~2% of complaints carrying a retired PLUTO lot number.)*

</details>

## License, citation, and disclaimers

- **License:** Scripts (`fetch.py`, `load.py`, `analyze.py`, `export_csv.py`, `render_charts.py`) are under the [MIT License](../LICENSE). Derived CSVs, `results.json`, `datapackage.json`, and `charts/` PNGs are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ([LICENSE-DATA](../LICENSE-DATA)), covering Arimove's compilation only and not upstream NYC Open Data or NOAA public-domain records (17 U.S.C. § 105).
- **Citation:** See [`../CITATION.cff`](../CITATION.cff) or cite as: *Arimove (2026), "Ten winters of NYC heat and hot water complaints (2016-17 to 2025-26)," Version 2026.11.16, https://github.com/arimove/arimove-open-data/tree/main/heat-complaints* (crediting NYC HPD `ygpa-z7cr` / `kj4p-ruqc`, NYC DCP PLUTO `64uk-42ks`, and NOAA NCEI `USW00094728`).
- **Disclaimers:** Provided as-is for informational purposes only, without warranty and not as legal or real estate advice. A 311/HPD complaint is an unverified report filed by a resident or caller, not an HPD inspection finding, code violation, or determination of landlord fault. Arimove is independent (not a broker or law firm) and is not affiliated with, sponsored by, or endorsed by the City of New York, HPD, DCP, or NOAA.
