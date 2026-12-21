# Contributing

## Add a dataset (PR touches README.md + data/datasets.json)

Must include: official source link, variables, resolution, period, format,
access route (open / free key / registration / paid), and your verification
evidence — byte counts for downloads, or dated probe results. "The link
worked once in 2023" is not evidence.

## Report a dead/changed endpoint

Issue with: dataset name, URL, date, error type (404 vs reset vs form change
vs new auth wall), and your network type. IMD changes its portal without
announcements; dated reports are how this registry stays useful.

## Rules

- Official sources first; mirrors only as labelled fallbacks.
- Don't commit downloaded data files (`.bin`, `.nc`) — scripts only.
- Scripts stay stdlib-only where they are in `scripts/`; heavy conversion
  conveniences belong in docs pointing at `imddata`/xarray.
- Respect IMD/provider terms: cache, back off, don't hammer endpoints.
