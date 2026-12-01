# Arimove Open Data

[![Validate derived data](https://github.com/arimove/arimove-open-data/actions/workflows/validate.yml/badge.svg)](https://github.com/arimove/arimove-open-data/actions/workflows/validate.yml)

Reproducible analysis scripts, tidy derived CSV/JSON datasets, and charts behind the New York City housing analyses on [arimove.com](https://arimove.com).
Raw downloads are not stored in this repository; each dataset folder includes a script that fetches the public source files again.

## Datasets

| Dataset | Coverage | Snapshot | Formats | Update cadence | Article & Lookup |
|---|---|---|---|---|---|
| [Ten winters of NYC heat and hot water complaints](heat-complaints/) | 2016-17 to 2025-26 | 2026-11-16 | 10 CSVs, JSON, PNG | Annual (post-winter) | [arimove.com/nyc-heat-complaints](https://arimove.com/nyc-heat-complaints) |

![NYC heat and hot water complaints across ten winters](heat-complaints/charts/ten_winters_trend.png)

*Deduplicated NYC 311/HPD heat and hot water complaints across ten legal heat seasons (Oct 1 to May 31) compared against weather-adjusted expectations from NOAA Central Park temperatures. Full tables, codebook, and methodology live in [`heat-complaints/`](heat-complaints/).*

## Quick start

Load any derived CSV directly from GitHub without cloning:

```python
import pandas as pd
winters = pd.read_csv("https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv")
```

Run the stdlib validation suite after cloning:

```bash
python3 -m unittest discover -s tests
```

## Licensing

Code is licensed under the [MIT License](LICENSE). Derived aggregate files (CSV and JSON), package metadata, and charts are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (see [LICENSE-DATA](LICENSE-DATA)): reuse them anywhere with attribution and a link to the source page.

Found a mistake? Open an issue or write to hey@arimove.com.

## How to cite

Use GitHub's "Cite this repository" button (powered by [`CITATION.cff`](CITATION.cff)), or cite as:

> Arimove. (2026). *Arimove Open Data: NYC Housing Datasets* (Version 2026.11.16) [Data set]. GitHub. https://github.com/arimove/arimove-open-data

## Disclaimers

- **Informational only, not legal or real-estate advice.** All scripts and derived figures are provided "as is" without warranty of accuracy, completeness, or fitness for any purpose. Arimove is not a real estate broker or law firm.
- **Complaints are not verified violations.** A 311/HPD heat or hot water complaint is an unverified report filed by a resident or caller, not an HPD inspection finding, code violation, or legal determination of landlord fault.
- **Sources and non-endorsement.** Derived from public datasets published via [NYC Open Data](https://opendata.cityofnewyork.us/) (NYC HPD and NYC Department of City Planning PLUTO, subject to NYC.gov / NYC Open Data Terms of Use; submitting agencies remain the authoritative source and update data continuously) and daily weather summaries from [NOAA NCEI](https://www.ncei.noaa.gov/) (U.S. federal public domain, 17 U.S.C. § 105). Arimove is independent and is not affiliated with, sponsored by, or endorsed by the City of New York, HPD, DCP, or NOAA.

## About Arimove

Ari is an AI that does the New York City apartment hunt for a renter: finds places, texts the brokers, and books the viewings. Arimove is not a broker. [arimove.com](https://arimove.com)
