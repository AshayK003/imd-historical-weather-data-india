# Methodology

## How datasets earn a row here

1. **Official source identified** (IMD Pune CMPG, IMD NDC, Copernicus CDS,
   UCSB CHIRPS, data.gov.in) — no random mirrors as primary sources.
2. **Access route walked by hand**: for IMD gridded products that means an
   actual POST download; success = byte count matches
   `days × nlat × nlon × 4` exactly, plus value-range sanity for temperature.
3. **Format recorded from the consuming tool's source** (`imddata` wheel
   inspected) *and* corroborated by the live bytes — neither alone suffices.
4. **Failures logged, not hidden**: connection resets, 403s, partner-gated
   portals all go in VERIFICATION_LOG.md with dates.

## Status meanings (data/datasets.json)

- `http-200` — probe URL responded 200 on `last_checked` (weekly CI refreshes).
- `live-download-verified` (log only) — full POST download byte-verified on 2026-12-21.
- `docs-only` — documented from provider pages; not probed/downloaded this round.
- `reset-here` / `http-403` may appear after CI runs from a given network —
  these describe the *checker's* network as much as the server.

## Maintenance

Weekly: `scripts/check_datasets.py --update` (landing-page probes only —
full-year downloads weekly would be wasteful and impolite). On incident
reports: row gets a dated note; dead endpoints move sections, never vanish silently.
