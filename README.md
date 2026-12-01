# Arimove Open Data

[![Validate data and scripts](https://github.com/arimove/arimove-open-data/actions/workflows/validate.yml/badge.svg)](https://github.com/arimove/arimove-open-data/actions/workflows/validate.yml)

**Clean, reproducible datasets on how New York City rental housing actually works, built from public city and federal records.**

NYC publishes rich housing records across HPD, DOB, DCP PLUTO, and 311, but the raw files are hard to use directly: duplicate rows, retired tax-lot IDs, mid-decade schema changes, and millions of rows split across agencies. This repository publishes the cleaned aggregate tables, exact source queries, documented quirks, and zero-dependency Python scripts behind the housing analyses on [arimove.com](https://arimove.com).

## Who this is useful for

- **NYC renters vetting an apartment:** Compare what a normal heat-complaint record looks like for a building of a given size and era, or look up any NYC street address directly at [arimove.com/nyc-heat-complaints](https://arimove.com/nyc-heat-complaints).
- **Journalists, tenant advocates, and housing researchers:** Download ready-to-use CSV tables (citywide ten-winter trends, weather-adjusted baselines, year-over-year repeat rates, building age and size breakdowns, and early-season cold spikes) with every limitation and source query documented.
- **Civic-tech developers and data analysts:** Reuse the standard-library Python pipelines to pull, deduplicate, and join NYC Open Data (`ygpa-z7cr`, `64uk-42ks`, `kj4p-ruqc`) with NOAA Central Park daily weather (`USW00094728`) without reinventing the data-cleaning edge cases.

![NYC heat and hot water complaints across ten winters](heat-complaints/charts/ten_winters_trend.png)

## Datasets

| Dataset | What it answers | Coverage | Files | Interactive page |
| --- | --- | --- | --- | --- |
| [**NYC Heat & Hot Water Complaints**](heat-complaints/) | Do the same NYC buildings lose heat every winter, and how much of last winter's 340,196-complaint record was just cold weather? | 10 winters (2016-17 to 2025-26), 2.45M complaints, 171,942 buildings | [10 CSVs](heat-complaints/derived/) · [Codebook](heat-complaints/derived/codebook.csv) · [JSON](heat-complaints/derived/results.json) | [Address lookup & article](https://arimove.com/nyc-heat-complaints) |

Raw source downloads (~460 MB) are not committed; each dataset folder includes a `fetch.py` script that pulls the original public files again. More NYC housing datasets (construction filings, broker-fee policy impacts, rent floors) will be added here as their analyses go live.

## Quick start

Load any table directly in Python, R, or DuckDB without cloning:

```python
import pandas as pd
winters = pd.read_csv("https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv")
```

After cloning, run the 17 zero-dependency validation checks (parity, schemas, checksums, and script syntax):

```bash
python3 -m unittest discover -s tests
```

## Why Arimove publishes this

[Arimove](https://arimove.com) builds Ari, an AI that handles the NYC apartment hunt for a renter: watching listings, texting brokers, and booking viewings (Arimove is not a broker and charges no broker fee). Because public NYC building records are messy and easy to misread, we publish the cleaned tables and code behind our housing research openly so anyone can check our numbers or build on them.

## License, citation, and disclaimers

- **License:** Scripts are under the [MIT License](LICENSE). Derived CSV/JSON tables, package metadata, and charts are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ([LICENSE-DATA](LICENSE-DATA)) and cover Arimove's compilation only, not underlying public records from [NYC Open Data](https://opendata.cityofnewyork.us/) (HPD, DCP PLUTO) or U.S. federal public-domain weather data from [NOAA NCEI](https://www.ncei.noaa.gov/) (17 U.S.C. § 105).
- **Citation:** Use GitHub's **Cite this repository** button ([`CITATION.cff`](CITATION.cff)) or credit Arimove alongside NYC HPD (`ygpa-z7cr`, `kj4p-ruqc`), NYC DCP PLUTO (`64uk-42ks`), and NOAA NCEI (`USW00094728`).
- **Disclaimers:** Provided as-is for general information only, without warranty and not as legal or real estate advice. A 311/HPD heat complaint is an unverified report filed by a caller, not an HPD inspection finding, code violation, or determination of landlord fault. Arimove is independent (not a broker or law firm) and is not affiliated with or endorsed by the City of New York, HPD, DCP, or NOAA.

Found a mistake or want to suggest a dataset? Open an issue or email `hey@arimove.com`.
