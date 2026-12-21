#!/usr/bin/env python3
"""Probe dataset landing pages/endpoints (stdlib only).

Weekly CI runs this with --update to refresh statuses in data/datasets.json.
For the IMD gridded endpoints we GET the form page only (200 = service up);
downloading whole years weekly would be wasteful — byte-exact download
verification lives in docs/VERIFICATION_LOG.md and scripts/download_gridded.py.
Exit 1 only on genuine 404/410/5xx; resets are reported, not fatal.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "datasets.json"
UA = {"User-Agent": "imd-historical-weather-data-india-checker/1.0"}


def probe(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers=UA, method="GET")
        with urllib.request.urlopen(req, timeout=35) as resp:
            resp.read(1024)
            return f"http-{resp.status}"
    except urllib.error.HTTPError as exc:
        return f"http-{exc.code}"
    except Exception:  # noqa: BLE001 - reset/timeout: network-shaped, reported not fatal
        return "reset-here"


def main() -> int:
    update = "--update" in sys.argv
    data = json.loads(DATA.read_text(encoding="utf-8"))
    today = date.today().isoformat()
    bad = []
    for e in data["datasets"]:
        url = e.get("probe_url") or e.get("source_url")
        status = probe(url) if url else "docs-only"
        print(f"{status:<14} {e['name']}")
        if status in ("http-404", "http-410") or (status.startswith("http-5") and len(status) == 6):
            bad.append(f"{e['name']}: {status}")
        if update:
            e["status"] = status
            e["last_checked"] = today
        time.sleep(1.5)
    if update:
        data["verified_on"] = today
        DATA.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"\nUpdated {DATA}")
    if bad:
        print("\nProblems:")
        for b in bad:
            print(" -", b)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
