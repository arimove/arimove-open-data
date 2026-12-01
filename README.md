# Arimove Open Data

[![Validate data and scripts](https://github.com/arimove/arimove-open-data/actions/workflows/validate.yml/badge.svg)](https://github.com/arimove/arimove-open-data/actions/workflows/validate.yml)

Code and derived datasets behind the New York City housing analyses on [arimove.com](https://arimove.com). Every number starts from public city and federal records, runs on standard-library Python, and ships as flat CSVs you can preview right here on GitHub or load directly into pandas, R, or DuckDB.

![NYC heat and hot water complaints across ten winters](heat-complaints/charts/ten_winters_trend.png)

## Datasets

| Dataset | Scope | Snapshot | Files | Article & lookup |
| --- | --- | --- | --- | --- |
| [**Ten winters of NYC heat and hot water complaints**](heat-complaints/) | 2.45M HPD 311 complaints, 171,942 buildings, 2016-17 to 2025-26 | Nov 16, 2026 | [10 CSVs](heat-complaints/derived/) · [Codebook](heat-complaints/derived/codebook.csv) · [JSON](heat-complaints/derived/results.json) | [arimove.com/nyc-heat-complaints](https://arimove.com/nyc-heat-complaints) |

Raw downloads (~460 MB) are not committed; each folder includes a `fetch.py` script that pulls the original public files again.

## Quick start

Read any derived table straight from GitHub without cloning:

```python
import pandas as pd
winters = pd.read_csv("https://raw.githubusercontent.com/arimove/arimove-open-data/main/heat-complaints/derived/winters.csv")
```

After cloning, verify every CSV, schema, checksum, and script (no third-party dependencies):

```bash
python3 -m unittest discover -s tests
```

## License, citation, and disclaimers

- **License:** Scripts are under the [MIT License](LICENSE). Derived tables, package metadata, and charts are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ([LICENSE-DATA](LICENSE-DATA)) and cover Arimove's compilation only, not underlying public records from [NYC Open Data](https://opendata.cityofnewyork.us/) (HPD, DCP PLUTO) or U.S. federal public-domain weather data from [NOAA NCEI](https://www.ncei.noaa.gov/) (17 U.S.C. § 105).
- **Citation:** Use GitHub's **Cite this repository** button ([`CITATION.cff`](CITATION.cff)) or credit Arimove alongside NYC HPD (`ygpa-z7cr`, `kj4p-ruqc`), NYC DCP PLUTO (`64uk-42ks`), and NOAA NCEI (`USW00094728`).
- **Disclaimers:** Provided as-is for general information only, without warranty and not as legal or real estate advice. A 311/HPD heat complaint is an unverified report by a caller, not an HPD inspection finding, code violation, or determination of landlord fault. Arimove is independent (not a broker or law firm) and is not affiliated with or endorsed by the City of New York, HPD, DCP, or NOAA.

Found an error? Open an issue or email `hey@arimove.com`.

---

*Published by [Arimove](https://arimove.com), where Ari watches NYC listings, texts brokers, and books apartment viewings (not a broker, no broker fee).*
