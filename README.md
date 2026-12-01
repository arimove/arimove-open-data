# Arimove open data

The scripts and derived figures behind the data pieces on [arimove.com](https://arimove.com), so anyone can check the numbers or reuse them.

| Piece | What is here | Read it |
|---|---|---|
| Ten winters of NYC heat and hot water complaints | Fetch and analysis scripts, every figure as JSON | [arimove.com/nyc-heat-complaints](https://arimove.com/nyc-heat-complaints) |

Each folder has its own README with the sources, the exact queries, the definitions and the known problems with the data.

## Sources

Everything starts from public data: NYC Open Data (HPD complaints, PLUTO, HPD's building list) and NOAA daily weather for Central Park. Raw downloads are not kept in this repo; the fetch scripts get them again.

## Using this

Code is under the [MIT License](LICENSE). The derived figures in each folder's `derived/` directory are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (see [LICENSE-DATA](LICENSE-DATA)): use them anywhere, with a link to the page they came from.

Found a mistake? Open an issue or write to hey@arimove.com.

## Disclaimers

- **Informational only, not legal or real-estate advice.** All scripts and derived figures are provided "as is" without warranty of accuracy, completeness, or fitness for any purpose. Arimove is not a real estate broker or law firm.
- **Complaints are not verified violations.** A 311/HPD heat or hot water complaint is an unverified report filed by a resident or caller, not an HPD inspection finding, code violation, or legal determination of landlord fault.
- **Sources and non-endorsement.** Derived from public datasets published via [NYC Open Data](https://opendata.cityofnewyork.us/) (NYC HPD and NYC Department of City Planning PLUTO, subject to NYC.gov / NYC Open Data Terms of Use; submitting agencies remain the authoritative source and update data continuously) and daily weather summaries from [NOAA NCEI](https://www.ncei.noaa.gov/) (U.S. federal public domain, 17 U.S.C. § 105). Arimove is independent and is not affiliated with, sponsored by, or endorsed by the City of New York, HPD, DCP, or NOAA.

## About Arimove

Ari is an AI that does the New York City apartment hunt for a renter: finds places, texts the brokers and books the viewings. Arimove is not a broker. [arimove.com](https://arimove.com)
