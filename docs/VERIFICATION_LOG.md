# Verification log

## 2026-12-21 — initial verification (all IMD gridded products)

Network: research machine in India; egress was intermittently hostile
(TLS resets on ~1/3 of attempts to several hosts, incl. imdpune.gov.in).
Retries were used throughout; statuses below are best-observed results.

| Check | Method | Result |
|---|---|---|
| GET rainfall.php / maxtemp.php / mintemp.php | urllib GET | ✅ HTTP 200 (after retries; resets on some attempts) |
| POST maxtemp=2024 | requests, retry adapter | ✅ HTTP 200, **1,406,904 bytes = 366×31×31×4 exactly** |
| Tmax 2024 values | numpy float32 parse | ✅ min 3.6 °C, max 48.1 °C, mean 30.9 °C (non-fill); fill (99.9) fraction 63.1% |
| POST rain=2024 | requests, retry adapter | ✅ HTTP 200, **25,495,560 bytes = 366×129×135×4 exactly** |
| POST mintemp=2024 via `scripts/download_gridded.py` | this repo's script | ✅ 1,406,904 bytes, size-verified by the script itself |
| Tooling cross-check | inspected `imddata` 0.2.0 wheel source | ✅ endpoints, POST params, grid dims, missing values match docs here |

ERA5 / CHIRPS / data.gov.in entries: documented from official provider
pages (access routes as of 2026-12-21); not download-tested this round
(CDS needs an account key; data.gov.in resource API needs a registered key).
Open-Meteo: HTTP 200 verified in sister repo awesome-india-free-apis, same day.
