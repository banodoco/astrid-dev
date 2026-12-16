# TS-19 evidence: Minkhole-structured fixture, Everything/Output-only views, preview vs export

Scratch evidence for the reports behind the two READY-PROOFs on #3162 (astrid-agent and astrid-app `task/126/TS-19`). CPU only, $0; deterministic labelled placeholder media (bt709 full range, an authored fixture choice) stand in for the 54 missing objects; no real media, no product code changed.

- `REPORT-phase1-agent.md`: fixture builder, 82 placeholders, Agent Output-only export (13 `output` clips).
- `REPORT-phase2.md`: App Everything view with chips; Output-only projection; preview vs export, first measurement (limited range media).
- `REPORT-phase3.md`: colour tagging and the Chrome/libyuv vs ffmpeg/swscale limited-range cause.
- `REPORT-phase4.md`: full-range placeholders, 130 of 130 sampled frames within the viewing-parity bound.
- `REPORT-phase5.md`: the Lead's question (RULING #3162 7661584706): preview 1269, real Agent export 1269, projection-implied 1269 frames; the earlier 1095-frame export was the phase-1 harness's own gapless concat; every-index comparison against two decoded exports.
