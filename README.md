# IMD Historical Weather Data for India — Organised Access to Gridded Rainfall & Temperature

> **Every climate/agri/water project in India starts with the same pain: "how do I actually download IMD's historical data?"**
> This repo organises IMD's gridded rainfall (1901–) and temperature (1951–) products — coverage, format, access route, exact file sizes — with tested download scripts and weekly endpoint checks. Plus the global alternatives (ERA5, CHIRPS) and when to use each.

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Downloads verified](https://img.shields.io/badge/byte--exact%20downloads-2026--12--21-brightgreen.svg)](#verification-status)
[![Weekly check](https://img.shields.io/badge/weekly%20endpoint%20check-GitHub%20Actions-2088FF.svg)](.github/workflows/weekly-check.yml)
[![Datasets](https://img.shields.io/badge/datasets-8-blue.svg)](#contents)

**Keywords:** IMD rainfall data download · IMD gridded data 0.25° · India historical weather dataset · rainfall NetCDF India 1901 · IMD temperature data · monsoon data India ML · prajeeshag imddata CLI · IMD Pune CMPG Griddata.

---

## Contents

- [Quick chooser](#quick-chooser--i-need-x-use-y)
- [Download IMD gridded data in 30 seconds](#download-imd-gridded-data-in-30-seconds)
- [Dataset catalogue](#dataset-catalogue)
- [File format specifics](#file-format-specifics)
- [Verification status](#verification-status)
- [Caveats](#caveats)
- [Related](#related)
- [Contributing](#contributing)

---

## Quick chooser — I need X, use Y

| I need… | Use | Access |
|---|---|---|
| Daily rainfall, whole India grid, 1901→ | **IMD 0.25° gridded rainfall** | open, per-year POST |
| Daily max/min temperature, 1951→ | **IMD 1° gridded Tmax/Tmin** | open, per-year POST |
| Exact station observations | **IMD National Data Centre** | registration / data-policy |
| Multi-variable hourly fields (wind, RH, pressure…) | **ERA5 (Copernicus CDS)** | free CDS account |
| Finer-resolution rainfall cross-check | **CHIRPS v2** (0.05°, 1981→) | open download |
| Point time-series by API, no files | **Open-Meteo archive** | no key |
| Pre-aggregated district tables | **data.gov.in resources** | free key |

---

## Download IMD gridded data in 30 seconds

IMD Pune's service (`imdpune.gov.in/cmpg/Griddata/`) takes a POST with the year and returns a raw float32 binary grid. Two ways to get it:

**This repo's stdlib script** (verifies byte counts, retries the flaky server):

```bash
python scripts/download_gridded.py rain 2024          # 25,495,560 bytes, verified
python scripts/download_gridded.py tmax 2020 2022     # 1° temperature, ~1.4 MB/yr
python scripts/download_gridded.py tmin 2024 --out-dir data/
```

**The `imddata` PyPI CLI** (by prajeeshag — converts straight to CF-NetCDF with xarray; our recommended path if you want analysis-ready files):

```bash
pip install imddata
imddata --name rain --syear 2020 --eyear 2022   # IMD_rain_2020.nc ...
imddata --name tmax --syear 2020
```

Raw `.bin` layout (both tools): little-endian float32, dimensions `[time][lat][lon]`, one file per year. Details + orientation/missing-value warnings: [docs/FORMATS.md](docs/FORMATS.md).

## Dataset catalogue

_Machine-readable version: [`data/datasets.json`](data/datasets.json), re-probed weekly by CI._

| Dataset | Variables | Resolution | Period | Access | Status 2026-12-21 |
|---|---|---|---|---|---|
| IMD gridded rainfall | rain mm/day | 0.25°, 129×135 | 1901– | open POST | ✅ byte-exact download verified |
| IMD gridded Tmax | Tmax °C | 1°, 31×31 | 1951– | open POST | ✅ byte-exact + values sane |
| IMD gridded Tmin | Tmin °C | 1°, 31×31 | 1951– | open POST | ✅ byte-exact download verified |
| IMD station/surface obs (NDC) | point obs, many elements | stations | varies | registration/data-policy | 📄 official portal |
| ERA5 (CDS) | multi-variable | 0.25° hourly | 1940– | free CDS key | 📄 docs |
| CHIRPS v2 | precip | 0.05° | 1981– | open | 📄 docs |
| Open-Meteo archive | hourly point series | model grid | 1940– | no key | ✅ API 200 (sister repo) |
| IMD aggregates via data.gov.in | district/subdivision tables | aggregates | varies | free key | 📄 docs |

## File format specifics

- **Rainfall grid:** lat 6.5→38.5°N (129 pts, 0.25°), lon 66.5→100°E (135 pts); missing = **−999.0**; leap-year file = 366×129×135×4 = **25,495,560 bytes exactly**.
- **Temperature grids:** lat 7.5→37.5°N, lon 67.5→97.5°E (31×31, 1°); missing = **99.9**; leap year = **1,406,904 bytes**.
- The rectangular grids cover ocean + neighbouring countries: in the 2024 Tmax file **63% of cells are fill values** — mask before computing anything.
- Orientation follows the `imddata` convention (lat ascending south→north in array order); sanity-check a known feature (e.g. Thar heat, Himalayan cold) before publishing maps. Corner cases and conversion worked examples: [docs/FORMATS.md](docs/FORMATS.md).

## Verification status

| Date | Check | Result |
|---|---|---|
| 2026-12-21 | POST `maxtemp=2024` → 1,406,904 bytes (exact); values 3.6–48.1 °C, mean 30.9 | ✅ |
| 2026-12-21 | POST `mintemp=2024` via `scripts/download_gridded.py` → 1,406,904 bytes (exact) | ✅ |
| 2026-12-21 | POST `rain=2024` → 25,495,560 bytes (exact) | ✅ |
| 2026-12-21 | GET form pages rainfall/maxtemp/mintemp.php | ✅ HTTP 200 (intermittent resets on some attempts — retry logic required) |
| 2026-12-21 | Open-Meteo API (sister repo) | ✅ HTTP 200 |

Full log incl. failures: [docs/VERIFICATION_LOG.md](docs/VERIFICATION_LOG.md). Method: [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Caveats

- **IMD's server is flaky** — connections reset mid-handshake often. Any serious pipeline needs retries/backoff (both download paths here have them) and should cache aggressively; don't re-download years you already have.
- **Data policy:** IMD's gridded products above are openly served; station archives via the National Data Centre follow IMD's data policy (registration/charges can apply) — confirm current terms before building a product on bulk station data. ERA5/CHIRPS/Open-Meteo carry their own licences/attribution rules.
- **Gridded ≠ observed:** IMD grids are interpolated from gauges (rainfall especially smooths extremes). If your study needs extremes fidelity, compare against station data or CHIRPS.
- **Fill values will poison your means** if unmasked (−999 rainfall, 99.9 temperature). The downloader verifies sizes; masking is on you.

## Related

- **[awesome-india-free-apis](https://github.com/AshayK003/awesome-india-free-apis)** — Open-Meteo & data.gov.in API access patterns (no-key weather APIs).
- A sister list of **live disaster-alert feeds** (IMD warnings, CWC floods, INCOIS) is a planned sequel — historical ≠ alerts.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New datasets need: official source link, resolution/period/format, access route, and — for anything claiming "verified" — a byte-count or documented probe in the verification log.

---

_Registry with tested download paths; IMD/ERA5/CHIRPS data remain under their providers' terms. Weekly endpoint checks via CI._
