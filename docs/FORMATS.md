# IMD gridded binary format — worked specifics

Source of truth for dimensions came from the `imddata` PyPI package
(prajeeshag/imddata, inspected 2026-12-21) and was then verified against
live downloads (byte counts + value ranges in VERIFICATION_LOG.md).

## Rainfall (IMD 0.25° gridded, Rajeev et al. product family)
- Endpoint: `POST https://imdpune.gov.in/cmpg/Griddata/rainfall.php` with `rain=<year>`
- Grid: lat = 6.5, 6.75, …, 38.5 (129 points); lon = 66.5, 66.75, …, 100.0 (135 points)
- Units: mm/day. Missing: **−999.0**. Start year: 1901.
- File size: `days_in_year × 129 × 135 × 4` bytes (float32). 2024 (leap): **25,495,560**.

## Temperature (IMD 1° gridded Tmax/Tmin)
- Endpoints: `maxtemp.php` (`maxtemp=<year>`), `mintemp.php` (`mintemp=<year>`)
- Grid: lat 7.5…37.5, lon 67.5…97.5 (31×31, 1°). Units °C. Missing: **99.9**. Start: 1951.
- File size: leap year **1,406,904** bytes. 2024 Tmax sanity: min 3.6 °C, max 48.1 °C, mean 30.9 °C over non-fill cells; fill fraction 63.1% (ocean + outside-India corners + no-data).

## Array order & orientation
Binary buffer is row-major `[time][lat][lon]`, float32 little-endian.
The `imddata` converter builds lat/lon coordinates ascending
(south→north, west→east) and reshapes directly — i.e. first row = southernmost
latitude band. **Before publishing maps, sanity-check orientation** with a
known feature (e.g. July rainfall maximum over the Western Ghats / northeast;
January Tmax minimum over the Himalaya). If your plot looks flipped, the fix
is `data[::-1]` on lat — check, don't assume.

## Converting to NetCDF / analysis
Recommended: `pip install imddata` (handles POST + retry + CF-NetCDF write),
or replicate: `np.frombuffer(buf, dtype='<f4').reshape((ndays, nlat, nlon))`
then mask `== missing_value` to NaN **before** any aggregation.
`scripts/download_gridded.py` in this repo deliberately stops at verified
`.bin` bytes (stdlib only); conversion layers need numpy/xarray by choice.

## Server behaviour notes (observed 2026-12-21)
- GET on the .php form pages: HTTP 200, but intermittent TLS resets (roughly
  1-in-3 attempts from the research network). POSTs behave the same way.
- Retry with backoff is not optional polish — it is the difference between
  "IMD data is unreachable" and a working pipeline.
- Responses are the raw binary (no compression); budget bandwidth accordingly
  (a century of daily rainfall ≈ 2.5 GB raw before conversion).
