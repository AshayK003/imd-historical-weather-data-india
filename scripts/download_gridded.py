#!/usr/bin/env python3
"""Download one year of IMD gridded rainfall / temperature data.

Stdlib only. IMD Pune's CMPG service accepts a POST with the year and
returns a raw float32 binary grid [time][lat][lon] (little-endian):

  rain : https://imdpune.gov.in/cmpg/Griddata/rainfall.php   POST rain=<year>
         0.25 deg, lat 6.5..38.5 (129), lon 66.5..100.0 (135), from 1901, mm/day, missing -999
  tmax : https://imdpune.gov.in/cmpg/Griddata/maxtemp.php   POST maxtemp=<year>
         1 deg, 31x31, from 1951, degC, missing 99.9
  tmin : https://imdpune.gov.in/cmpg/Griddata/mintemp.php   POST mintemp=<year>
         1 deg, 31x31, from 1951, degC, missing 99.9

The script verifies the downloaded byte count against days*lat*lon*4
(a built-in integrity check), with retries because IMD's server drops
connections intermittently. Convert .bin to NetCDF with xarray, or use
the `imddata` PyPI CLI (see README) which does the whole job.

Usage:
    python scripts/download_gridded.py rain 2024
    python scripts/download_gridded.py tmax 2020 2022 --out-dir data/
"""
import argparse
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

UA = {"User-Agent": "imd-historical-weather-data-india downloader/1.0 (research)"}
KINDS = {
    "rain": ("https://imdpune.gov.in/cmpg/Griddata/rainfall.php", "rain", 129, 135, 1901),
    "tmax": ("https://imdpune.gov.in/cmpg/Griddata/maxtemp.php", "maxtemp", 31, 31, 1951),
    "tmin": ("https://imdpune.gov.in/cmpg/Griddata/mintemp.php", "mintemp", 31, 31, 1951),
}


def expected_bytes(kind: str, year: int) -> int:
    _, _, nlat, nlon, _ = KINDS[kind]
    ndays = 366 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 365
    return ndays * nlat * nlon * 4


def fetch(kind: str, year: int, retries: int = 4) -> bytes:
    url, param, *_ = KINDS[kind]
    body = urllib.parse.urlencode({param: str(year)}).encode()
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, data=body, headers=UA)
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = resp.read()
            if len(data) == expected_bytes(kind, year):
                return data
            last_exc = ValueError(f"size mismatch: got {len(data)}, expected {expected_bytes(kind, year)}")
        except Exception as exc:  # noqa: BLE001 - IMD drops connections; retry is the feature
            last_exc = exc
        print(f"  attempt {attempt} failed ({last_exc}); retrying...", file=sys.stderr)
        time.sleep(2 * attempt)
    raise RuntimeError(f"download failed after {retries} attempts: {last_exc}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Download IMD gridded rainfall/temperature (.bin, float32)")
    parser.add_argument("kind", choices=sorted(KINDS))
    parser.add_argument("syear", type=int)
    parser.add_argument("eyear", type=int, nargs="?", default=None)
    parser.add_argument("--out-dir", default=".")
    args = parser.parse_args(argv)

    eyear = args.eyear or args.syear
    first_year = KINDS[args.kind][4]
    if args.syear < first_year:
        print(f"warning: {args.kind} starts {first_year}; clamping", file=sys.stderr)
        args.syear = first_year

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for year in range(args.syear, eyear + 1):
        target = out / f"IMD_{args.kind}_{year}.bin"
        if target.exists():
            print(f"exists, skipping: {target}")
            continue
        print(f"downloading {args.kind} {year} ...")
        data = fetch(args.kind, year)
        target.write_bytes(data)
        print(f"saved {target} ({len(data)} bytes, verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
