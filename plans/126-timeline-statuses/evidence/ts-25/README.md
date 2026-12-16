# TS-25 evidence: Minkhole shot files as stored plans

Scratch run, CPU only, $0, no media regenerated or substituted (54 media objects stay missing). Shot files: astrid-marketing `projects/into-the-minkhole/shots/` at `05977c50e5e1b52f98688f04c5cd28ae77934778` (24 shot files). The cut `v18-real-assets/minkhole-cut.astrid` is not at that commit; it was read from astrid-marketing main `0dcdff1a500af9694ea43b7f8c6e9dd56f248cb5` (sha256 367f8a2d…d01d0c). Agent and App at `release/17/plan-126` (7170207b, c625ee5).

- `plan-list-assets.txt` / `.json`: final `timelines shots plan list --assets` through a real scratch Runtime: 24 rows, statuses and empty-slot counts match each shot file.
- `REPORT-cli.md`: every command with exit codes, the three CLI verbs that refused (`edit --split`, `plan convert`, `shots text set`) and the native Runtime commands used instead.
- `REPORT-offline.md`: the earlier SDK-only pass (before the Runtime was available); `plan-list-assets-offline.txt` its listing.
- `REPORT-screenshots.md` and the three PNGs (downscaled to 1920 px; the original 3840x3500 sha256 values are in `screenshots-original-sha256.txt`): plan cards of s22-wordmark (a still: its one input is missing media, shown as "No preview"; its stored plan has no make slot), s05-by-the-way (a footage edit) and s08-reach-to-land (multi-step: nine inputs, three empty "To make" slots).
- Units: ts25-n1, ts25-n2, ts25-n3 (Muse Ember, route N), holder h3-ts25-n1.
