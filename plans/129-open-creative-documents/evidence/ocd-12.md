# OCD-12 handoff record — accepted independent package (Ember e1)

> **Reissued.** The candidate identity, hashes and terms in this record were superseded on 13 Dec 2026 by [ocd-12-reissue-1.md](ocd-12-reissue-1.md) (candidate `771cdf80`, merged to Teimlein `main` as `69596fb7`). The rest of this record still holds.

**Handoff:** isolated handoff of the exact accepted candidate to Plans 130 and 102, under the Lead DECISION on #4084 (comment 7667039722). Both consumers may build on the package but must not redistribute it. Nothing is published, tagged, released or merged to main; Teimlein stays on `release/18/plan-129`. When the owner decides, option 1 runs later as a separate step with its own record.

This record contains only facts verified by running or reading for this handoff, plus facts explicitly marked as recorded in the candidate docs. No rebuild or change was made between acceptance and handoff: the candidate was rebuilt from a clean clone and the hashes below match exactly.

## Identity

| Item | Value |
| --- | --- |
| Repository | `banodoco/teimlein` (public) |
| Revision | `dadde2024d3c8cc424b31628f237456895d75a9c` |
| Branch | `release/18/plan-129` (the candidate checkout is detached at `origin/release/18/plan-129`; confirmed with `git -C /home/user/work/tipcheck rev-parse HEAD`) |
| Licence (code) | Apache-2.0 |
| Licence (prose) | CC-BY-4.0 |
| Licence (media) | CC0-1.0 |
| Owner | banodoco (repository owner) |
| Interim technical maintainer | the Plan 129 orchestrator, limited to `release/18/plan-129` |
| Permanent steward | owner, open |
| Backup release contact | owner, open |
| Distribution terms | none yet, no publication |
| Published | false (no tag, no upload, no registry, no `main` merge) |

Licence texts ship in the archive (`LICENSE.md`, `LICENSES/Apache-2.0.txt`, `LICENSES/CC-BY-4.0.txt`, `LICENSES/CC0-1.0.txt`). Third-party material retains its own terms; an external media reference grants no rights to the media.

## Versions

Frozen wire values (`spec/contract.md` Section 1; reject any other value with `INVALID_SCHEMA`):

| Name | Value |
| --- | --- |
| `schema_version` | `0` |
| `profile_id` | `provisional.open-timeline/otio-profile@0` |
| `otio_version` | `0.18.1` |
| Batch protocol version | `0` |
| Producer declaration schema (`DECLARATION_SCHEMA_VERSION`) | `0` |
| Managed-ID registry and manifest schema (`open_timeline/locate.py`) | `0` |
| Adapter request and response `schema_version` (`open_timeline/adapters.py`) | `0` |

Implementation and adapter versions:

| Surface | Version or status |
| --- | --- |
| Package (`pyproject.toml`) | `open-timeline` `0.0.0.dev0` (provisional, unpublished; no console entry point; invoked as `python3 -m open_timeline.<module>`) |
| Reference implementation (`open_timeline/`) | standard-library-only Python; no runtime dependencies; no separate version number beyond the package version above |
| OTIO profile module (`open_timeline/otio_profile.py`) | frozen v0 mapping (`SerializableCollection.1`, `Clip.2`, `metadata.p`), OTIO `0.18.1` |
| Python client (`clients/python/client.py`) | implementation extension; subprocess CLI wrapper; no editing rules of its own; no separate version |
| TypeScript client (`clients/typescript/client.mjs`) | implementation extension; plain Node ESM subprocess wrapper; no build step, no npm dependencies; no separate version |
| `teimlein.compose` extension (`open_timeline/compose.py`) | implementation extension in the Section 10.2 `extensions` envelope; not a v0 wire claim |
| Adapters (`open_timeline/adapters.py`) | implementation extension beside `producers.invoke_producer`, which still always refuses with `EXECUTION_DENIED` |

Pinned test dependencies (`tools/proof-requirements.txt`, the governing pin; production code needs nothing beyond the standard library):

```text
iniconfig==2.3.1
packaging==26.4
pluggy==1.7.0
Pygments==2.21.0
pytest==8.4.2
```

## Artifact digests

Rebuilt for this handoff from a clean clone (`git clone /home/user/work/tipcheck /tmp/ocd12-clone`, checked out at the revision above; the read-only candidate checkout was not modified):

```sh
python3 tools/build_release.py --commit dadde2024d3c8cc424b31628f237456895d75a9c --out-dir <abs dir>
```

Run as `python3 /tmp/ocd12-clone/tools/build_release.py --commit dadde2024d3c8cc424b31628f237456895d75a9c --out-dir /tmp/ocd12-build`. Result (exit 0):

| Artifact | SHA-256 | Size |
| --- | --- | --- |
| `open-timeline-0.0.0.dev0.tar.gz` | `876f5e2f4956c4c8e6065a6dabbb23ab68f318c77ce3724e1658c582b46a8860` | 435337 bytes, 124 files |
| `MANIFEST.json` | `c859075ef1c12f34b30fc23433b34a3b886d4d287db9703b21e79534b0e9a97d` | — |

These match the accepted digests exactly. Per-file SHA-256 hashes and sizes live in the release `MANIFEST.json` `files` list (124 entries); obtain them by running the build command above, which writes `MANIFEST.json` beside the archive and prints the archive SHA-256. The builder takes all bytes from the recorded commit (`git ls-tree` and `git show`), never from the working tree, so a dirty tree cannot change the archive. Determinism: sorted entries, mtime 0, uid/gid 0, mode `0644`, gzip mtime 0.

## Clean build instructions

From the repository root at the exact candidate revision, on a host with none of the project state carried over:

1. Check out the exact revision into a fresh directory and record it: `git rev-parse HEAD` must equal `dadde2024d3c8cc424b31628f237456895d75a9c`.
2. Build the candidate (standard library only, no network-installed build tools):
   `python3 tools/build_release.py --commit dadde2024d3c8cc424b31628f237456895d75a9c --out-dir <abs dir>`.
   Output: `<abs dir>/MANIFEST.json` and `<abs dir>/open-timeline-0.0.0.dev0.tar.gz`. A commit mismatch refuses the build with a non-zero exit.
3. Replay in a fresh venv with only the pinned test requirements (see Replay below). Production code needs nothing beyond the standard library; the setuptools backend declared in `pyproject.toml` is for conventional builds in a build venv and is not used by the deterministic builder or required for replay.
4. Verify corpus media through the runner, not a raw file hash: `python3 -m open_timeline.corpus corpus/cafe/manifest.json` checks each synthesised medium against the `sha256:` digests in `corpus/cafe/manifest.json`. Expected answers are never updated by a check.

## Replay

Exact replay command (absolute paths; work dir outside any repo and empty):

```sh
python3 /tmp/ocd12-clone/tools/replay_release.py --archive /tmp/ocd12-build/open-timeline-0.0.0.dev0.tar.gz --manifest /tmp/ocd12-build/MANIFEST.json --work-dir /tmp/ocd12-replay-work --result-out /tmp/ocd12-replay-result.json
```

Canonical form: `python3 tools/replay_release.py --archive <abs path to open-timeline-0.0.0.dev0.tar.gz> --manifest <abs path to MANIFEST.json> --work-dir <abs empty directory outside any repo>`. The replay extracts the archive into the work dir, verifies the archive hash and every per-file hash and size against the manifest, creates a fresh venv, installs only `tools/proof-requirements.txt`, and runs the documented commands. It prints one machine-readable JSON result and exits non-zero on any mismatch. A missing Node or `opentimelineio` is a recorded skip, never a pass.

Result of this run (full replay, not `--quick`; Python 3.13.18, Node v22.23.5 on this host):

- `ok: true`; `hash_status: pass`; `hash_errors: []`; candidate commit `dadde2024d3c8cc424b31628f237456895d75a9c`.
- 17 commands: 15 pass, 2 skip, 0 fail.
- Recorded skips: `git rev-parse HEAD` (extracted tree has no `.git` of its own; the commit is recorded in the manifest, not verified by that step) and `opentimelineio version probe` (`opentimelineio not installed; guarded stock-OTIO tests skip (not a pass)`).
- Full suite `python3 -m pytest -q`: pass, 662 passed, 17 skipped. Support-policy test: 13 passed. Corpus runner: all four cases passed (`cafe.basis`, `cafe.trim`, `cafe.pin`, `duplicate.identical`). Focused proof, OTIO profile write/check/read round-trip identity, flattened-export refusal, renderable render and byte-identical regeneration: all pass.

The clean-host replay in the candidate evidence ran on the orchestrator container, not a hosted runner; this handoff replay likewise ran on the orchestrator container (this host). No workflow runs the full replay.

## Supported profiles and platform claims

Copied from `docs/RELEASE-CHECKLIST.md` (no new claims). A platform without evidence there is not claimed; in particular Python 3.13 in hosted CI, Windows and macOS hosts, browser or WASM execution, and native bindings are `not claimed`.

| Platform | Claim | Evidence on record |
| --- | --- | --- |
| Python 3.12 on hosted ubuntu-24.04 CI | Supported | `.github/workflows/focused-proof.yml`: `runs-on: ubuntu-24.04`, `python-version: '3.12'`; the workflow checks out the exact dispatched SHA and runs `tools/focused_proof.py` per selector in a fresh venv |
| Python 3.13 locally | Supported locally; not a CI claim | Local development measured on Python 3.13.18 (`clients/DECISION.md`, `examples/portable-edit-demo/RESULTS.md`); reproduce locally with the commands below before claiming it for a candidate |
| Node 22 for the TypeScript client | Supported | `clients/DECISION.md` measured Node v22.23.5; `clients/typescript/client.mjs` is plain Node ESM with no build step and no npm dependencies |
| Production runtime | Standard library only | `open_timeline/` imports only the Python standard library; in particular there is no `opentimelineio` import in production code (the OTIO profile module serialises by hand) |
| OpenTimelineIO 0.18.1 | Optional tests only | `tests/test_interchange.py` and `tests/test_portable_edit_demo.py` use `pytest.importorskip("opentimelineio")`, so hosted CI skips the stock-OTIO checks; the demo record (`examples/portable-edit-demo/RESULTS.md`) used a throwaway venv with `opentimelineio==0.18.1` and recorded stock `__version__` `0.18.1` |

Supported profiles in this handoff: the frozen v0 editable view (`schema_version` `0`, `profile_id` `provisional.open-timeline/otio-profile@0`, `otio_version` `0.18.1`), the Section 12 batch wire (batch protocol `0`, operations below), and the OTIO profile mapping of Section 5 with the same identifier. Provisional and implementation-extension surfaces (per-result `windows`, `teimlein.compose`, clients, adapters, callable-only `move_use`) carry no frozen wire claim; see the capability matrix below.

## Known losses and issue owners

Open limitations copied from `docs/COMPATIBILITY.md` (items (a)–(o) and UF-6; the same list is in the candidate manifest `open_limitations`). Items (a) and (b) are fixed in R1.5; the rest are open. Where the candidate states no owner or next step, the owner is recorded as owner, unassigned.

- (a) adapter pin swap between hash and exec — fixed in R1.5 (`open_timeline/adapters.py`: `_verify_pin` hashes the admitted path, then the command launches that path again). A pinned producer now runs a verified staged copy from a private temporary directory, so swapping the original after hashing cannot change what runs. Next step: none for the swap itself; residual limits are recorded in the R1.5 ruling (waitid fallback race, best-effort group-gone poll, staged single-file pinned producers).
- (b) a detached grandchild survives a successful run — fixed in R1.5 (`open_timeline/adapters.py`: `_run_bounded` formerly killed the process group only on timeout or overflow). The whole process group is now also killed after a normal exit, so a detached grandchild does not outlive a successful run. Next step: none for the grandchild itself; see (a).
- (c) a relative admission root resolves against cwd (`open_timeline/adapters.py`: `_resolve_admitted` joins a relative root to `Path.cwd()`). Owner, unassigned.
- (d) a setsid child escapes and admission is not a sandbox (`open_timeline/adapters.py`: producers run with `start_new_session=True`; admission is a pin check, as its docstring states, not confinement). Owner, unassigned.
- (e) stronger overlay and flattening proofs (OCD-10c condition 4) (`open_timeline/adapters.py`: `composite_over`, `compare_frames_at_times`, `flattening_report`). Owner, unassigned.
- (f) borrowed diagnostic codes INVALID_MEDIA, OUTPUT_EXISTS and INVALID_RANGE-for-timeout must be reconciled with §11.2 (OCD-10c condition 5) (`open_timeline/render.py`, `open_timeline/adapters.py` use codes absent from the Section 11.2 catalogue in `spec/contract.md`; timeouts report `INVALID_RANGE`). Owner, unassigned.
- (g) the Python client does not wrap timeout or missing-interpreter errors in ClientError and has no output cap (`clients/python/client.py`: `_run` lets `TimeoutExpired` and missing-interpreter errors escape unwrapped and sets no output bound; the TypeScript client caps output at 64 MiB). Owner, unassigned.
- (h) clients do not guard '-'-prefixed arguments (`clients/python/client.py`, `clients/typescript/client.mjs`: paths and option values are passed to the CLI verbatim). Owner, unassigned.
- (i) expected_reads do not bind to the operation target (`open_timeline/edit.py`: `expected_reads` are checked against the basis as a whole, so two equal-duration uses are indistinguishable by that check alone; callers must check scoped `changed_ids`). Owner, unassigned.
- (j) a §12.3 addendum for `windows` (`open_timeline/edit.py` emits the per-result `windows` field that the exact Section 12.3 shape in `spec/contract.md` does not yet list; the addendum shape and semantics are specified in `docs/CLARIFICATIONS.md` Section 2 pending promotion by a new freeze). Owner, unassigned.
- (k) compose validation reports in object order rather than §7 stage order (`open_timeline/compose.py`). Owner, unassigned.
- (l) teimlein.compose is an implementation extension, not a v0 wire claim (`open_timeline/compose.py`: `NAMESPACE = "teimlein.compose"` lives in the Section 10.2 `extensions` envelope). Owner, unassigned.
- UF-6 (approved limitation, disclosed): Winter's `foreground` snow track covers the full film above the `picture` and `reflection` tracks, so in a composite render it occludes the nested 2x `interior` shot and the `glass` reflection. The 2x interior mapping is verified via compose and resolve, not via rendered pixels (`open_timeline/compose.py`). Owner, unassigned.
- (m) Winter as shipped refuses to render because its `corpus/winter/media/*.json` members are descriptors, not bytes (`open_timeline/render.py` needs media bytes for the members the Winter film references). Owner, unassigned.
- (n) the independent consumer's Winter render ran on media synthesized by the trial, not on shipped bytes, so it is not evidence that the shipped Winter corpus renders as shipped. Owner, unassigned.
- (o) the `teimlein.compose` grade, dissolve, opacity and transform facts never reach pixels in the reference renderer; they appear only as loss notices (`open_timeline/render.py` records loss notices for `teimlein.compose` extension facts and does not interpret their values). Owner, unassigned.

## D15 disposition

Decision D15 (12 Dec 2026) keeps D2 and OCD-6 in force for v0: expose one set of timeline operations and isolate OTIO conversion and its duplicated fields from ordinary editing, producers and clients. `docs/COMPATIBILITY.md` states the binding conditions: the profile reader must recompute the native projection from `metadata.p` facts and refuse native-only edits and stripped metadata (`INVALID_SCHEMA` or `PRESERVATION_REQUIRED` per Section 5.2); "stock OTIO opens it" is never the same as "profile-valid"; callers must check the scoped `changed_ids` (and `windows` where present) because a coherent wrong-target batch applies.

What the evidence supports (summarised from the repo docs and the OCD-9c record in `examples/portable-edit-demo/RESULTS.md`; no new policy is decided here):

- Stock OTIO 0.18.1 recovers a useful cut (tracks, kinds, clip order, ranges, the trim and the trailing gap, untouched music), but cannot distinguish the two `Café` clips by name and recovers convention-only facts (exact clocks, speeds, pins, defaults, digests, notes, extensions, status, derived-gap flag, member identity) only through `metadata.p`.
- Profile readback preserves intent: reconstructing the view from `metadata.p` reproduced the authored view exactly, including across a stock read/write round-trip, for basis, result and the pinned tiny example.
- External edits are safely detectable, not safely returnable: a native-only range edit and a stripped pin both open in stock OTIO and both fail the profile checker (`INVALID_SCHEMA`); the authored intent remains recoverable from `metadata.p` only when `metadata.p` survives. A refused external trim is recorded as a limitation on round-trip editing, even though the original is preserved.
- The OCD-9c disposition therefore keeps the OTIO profile per D2 and does not trigger the D15 native-model-adapter comparison on that evidence: no routine edit in the demo required duplicate manual maintenance, a second embedded document, or OTIO-specific client logic. It releases dependent cards with two stated conditions: the profile reader must implement recompute-and-refuse, and no card may treat stock-OTIO-openable as profile-valid. If a later case proves ordinary edits need OTIO-specific client logic, that is the recorded trigger to re-open the adapter comparison as a separate proposal; this handoff does not decide that question.

## Versioned operations and capability and loss matrix

Versioned operations (Section 12 wire catalogue, batch protocol `0`; an operation not listed here is not a wire operation):

| `op` | Effect |
| --- | --- |
| `trim_use` | Set the use duration on its own track; `expected_duration` mismatch is `STALE_BASIS` |
| `set_pin` | Add or replace the local pin for that family on that placement only |
| `clear_pin` | Remove the local pin for that family from that placement only |
| `set_default` | Move the movable default for that `(definition, family)` only (`target` is `null`) |
| `annotate` | Set or remove the use annotation (`note` string or `null`) |

The callable-only `move_use` in `open_timeline/edit.py` is an implementation extension; a wire batch naming it is refused with `INVALID_SCHEMA`. Per-result `windows` (entries `{id, before, after}` for uses whose film window changed) is a provisional additive field specified in `docs/CLARIFICATIONS.md` Section 2, pending a Section 12.3 addendum (open item (j)). `changed_ids` is a set (emitted sorted lexicographically by the reference CLI, including derived gaps as `<film-id>/<track-id>/gap/trailing`); compare it unordered and check it on every applied or previewed result.

Capability by layer (from `docs/COMPATIBILITY.md` and `examples/interchange/MATRIX.md`; classes are `exact`, `requires-convention`, `export-only`, `refused`):

| Layer | Supports | Does not support / limits |
| --- | --- | --- |
| Format (editable view, Sections 3–4, 6–8) | Strict JSON (duplicate keys and non-finite numbers rejected), exact rational time with one rounding per shared boundary, per-track gaps with one derived trailing gap, one nested definition level, resolver precedence, unknown optional data and notes preserved verbatim | Deeper nesting refused; duplicate `(definition, revision)` pairs refused (identical or conflicting); unknown required versions, fields or operations refused with `INVALID_SCHEMA` |
| Edit (Section 12 wire) | Atomic guarded batches (`trim_use`, `set_pin`, `clear_pin`, `set_default`, `annotate`); dry-run preview writes nothing; a refused batch leaves the file byte-for-byte unchanged; scoped `changed_ids` and provisional `windows` report target and rippled uses | `move_use` is callable-only, not wire; `expected_reads` do not bind to the operation target (item (i)); an applied edit rewrites the whole document canonically (layout only, `docs/CLARIFICATIONS.md` Section 7) |
| Compose (`teimlein.compose` extension, `open_timeline/compose.py`) | Evaluation plan for nested timing, layer order (later film tracks draw above earlier ones), curves, scoped effects, transition handles, opacity and transform as evaluation facts; dissolve contributors labelled with handle-local time | Implementation extension, not a v0 wire claim (item (l)); validation reports in object order, not Section 7 stage order (item (k)); grade, dissolve, opacity and transform never reach pixels (item (o)); Winter `foreground` occludes interior and glass in a composite render (UF-6) |
| Render (Section 13 portable subset, `open_timeline/render.py`) | Ordered picture compositing with black gaps, uncompressed PCM mixing, selected-range render equal to slicing the full render; loss notices for `teimlein.compose` facts in range | Portable subset only; no general codecs; Winter as shipped refuses (`INVALID_MEDIA`) and Café corpus as shipped refuses (`MISSING_MEDIA`) (Café refuses because the locator file `media/cafe-a.mov` is absent from the shipped corpus; Winter's `corpus/winter/media/*.json` members are descriptors, not bytes: items (m), (n)); unknown required effects and producer claims refused, never silently dropped |
| OTIO profile (Section 5, `open_timeline/otio_profile.py`) | Reversible `metadata.p` round-trip for every view field; CLI `write`, `check`, `read`, `export-flattened` (exit 0 ok, 1 refused, 2 unreadable); recompute-and-refuse on native mismatch and on missing `metadata.p`; authored profile may be labelled `editable` | Stock readers see only `exact` facts (track order, item order, frame-exact authored gaps); clock, member identity, defaults, selections, pins, speeds, placed durations at speed ≠ 1, internal cuts, handles, derived gaps, notes, extensions, effects and status are `requires-convention` (invisible to stock readers) and `export-only` when flattened; flattened exports are never labelled editable; AAF, EDL and XML refused and unclaimed (Section 5.4) |
| Producers and adapters (Sections 9–10, `open_timeline/producers.py`, `open_timeline/adapters.py`) | Declarative required-producer recognition (`vendor.producer` object with boolean `required: true` is required; everything else inert); explicit admitted adapter execution path beside the always-refusing `invoke_producer`; inspection and formatting never execute, probe, fetch or install | No producer kind is admitted in v0 (`UNSUPPORTED_PRODUCER`; sequence-only versus direct access `UNSUPPORTED_SEEK`); admission is a pin check, not a sandbox (items (c), (d), (e)); borrowed diagnostic codes await reconciliation (item (f)) |

Loss summary for a stock OTIO reader (from `trials/consumer/SCORECARD.md` step 4, re-checked against real stock OTIO 0.18.1 locally in the trial): music placed duration recovers native 720.0 frames while the authored 1440000 samples exist only in `metadata.p`; the Winter interior placed duration (288 frames) recovers only the source envelope 0..240 (body gap and 2× internal cut invisible natively); speeds invisible natively; the titles clip native name is the display name `Winter` while `item_id` `title` is metadata-only; derived trailing gaps appear as ordinary `Gap.1` items; defaults, selections, pins, digests, notes, effects, status and extension data are metadata-only.

## Original cut and guarded trim (verified runs)

All runs below were made from the clean clone at the revision above (`/tmp/ocd12-clone`), Python 3.13.18 and Node v22.23.5 on this host, against copies of the corpus files. Applied batches rewrite their target copy; the corpus originals were never edited.

Fixture and example hashes (SHA-256 of file bytes):

| File | SHA-256 |
| --- | --- |
| `corpus/cafe/inputs/basis.json` | `f8a3418dc77997c6e72bf73f259cadbc841759b92caf41a4c0ba5fe7a73eccb4` |
| `corpus/cafe/inputs/trimmed.json` | `e4fb101f6ea62d76a87dc7949f04d2a6697e482942a3f30b45d38e3c81fe83b5` |
| `corpus/cafe/ops/trim.json` | `df10722bb2f33b2cd155c8a05d9e7ccc377de8be04aaa9634b0552cfaaed2063` |
| `corpus/cafe/expected/trim.json` | `4638b57195af109f7bf0d42f4ec0e0794945f903786a4117958d81f946b78393` |
| `corpus/cafe/manifest.json` | `b90d819d7334cbba842addc8e27b756e1393303e7b0bffafb3f49cf6ecd7d95c` |
| `examples/renderable/cafe.json` | `a86d7991f7673a3e1ed53738292a1b24c1c069ff95dab46a203304fb21aee06c` |
| `examples/interchange/cafe.otio` | `8ae538e84566d28a14de1744a3a44799a6f56d508d9f8f582927d4c46d7b598c` |
| `examples/interchange/winter.otio` | `4a26d277df0f63fdd05273250f4c229e937b608ff765cea7f82a1df894b632da` |
| `corpus/winter/winter.json` | `03a56988c903c84a574820d484229eca81184936dd8b098ad59d42346c4f4d50` |

Corpus media digests (synthesised bytes, from `corpus/cafe/manifest.json` via the candidate manifest): `media/cafe-a.json` and `media/cafe-b.json` are `sha256:1c36fff967709befddfe6b84720e5f3a42e0f58535049b93a50aaa39224649d1` in every case; `media/score-s.json` is `sha256:f24419f0892a341c2f7ae975289902ab1f08abc823a4e7581fa9d4354643ad18`. The corpus runner (`python3 -m open_timeline.corpus corpus/cafe/manifest.json`, exit 0) reported all four cases passed: `cafe.basis`, `cafe.trim`, `cafe.pin`, `duplicate.identical`.

### Original cut (Café basis)

Basis: film `C0` is 144 frames at 24/1 fps; picture holds `u1` `[0,72)` (source `[24,96)`) and `u2` `[72,144)` (source `[24,96)`), both display-named `Café` from `cafe@7` member `A`; music `score` holds 288000 samples per channel. Inspection (`python3 -m open_timeline.inspect <basis> --json --at <frame>`, exit 0):

| Film frame | Contributor | Source index |
| --- | --- | --- |
| 71 | `C0/picture/u1` | 95 |
| 72 | `C0/picture/u2` | 24 |
| 131 | `C0/picture/u2` | 83 |
| 132 | `C0/picture/u2` | 84 |

Validation (`python3 -m open_timeline.text validate <basis>`) printed `valid` (exit 0).

### Guarded trim through the Python client

Exact invocation (on a copy of the basis; the shipped sample sends the `corpus/cafe/ops/trim.json` request verbatim as Section 12.1 wire JSON through `clients/python/client.py` `batch()` to `python -m open_timeline.edit batch`):

```sh
python3 clients/python/example.py /tmp/ocd12-client-py/cafe.json
```

Normalized response (exit 0; the sample then prints the inspect-at-72 result, summarised below):

```json
{
  "schema_version": 0,
  "profile_id": "provisional.open-timeline/otio-profile@0",
  "basis": {"document_id": "doc/cafe-twice", "basis_id": "C0"},
  "status": "applied",
  "results": [
    {
      "id": "op1",
      "status": "applied",
      "changed_ids": ["C0/picture/gap/trailing", "C0/picture/u2"],
      "windows": [
        {
          "id": "C0/picture/u2",
          "before": {"start": {"num": "72", "den": "1", "unit": "frames"}, "end": {"num": "144", "den": "1", "unit": "frames"}},
          "after": {"start": {"num": "72", "den": "1", "unit": "frames"}, "end": {"num": "132", "den": "1", "unit": "frames"}}
        }
      ],
      "diagnostics": []
    }
  ],
  "patch": [
    {"path": "film/tracks[0]/items[1]/duration", "before": {"num": "72", "den": "1", "unit": "frames"}, "after": {"num": "60", "den": "1", "unit": "frames"}}
  ],
  "omissions": []
}
```

Inspect at frame 72 on the trimmed copy (via the client) returned contributors `C0/picture/u2` (film `[72,132)`, source start 24, duration 60, source index 24, `family-default`, `cafe@7` member `A`) and `C0/music/score` (source index 144000). The trimmed copy hashes to `e4fb101f…` (the checked-in `trimmed.json` bytes).

### Guarded trim through the TypeScript client

Exact invocation (same request bytes, plain Node ESM, no build step):

```sh
node clients/typescript/example.mjs /tmp/ocd12-client-ts/cafe.json
```

The TypeScript client returned the byte-identical batch response and inspect result above, and its result file is byte-identical to the Python client result file (both `e4fb101f…`). Neither client computes a placement, window, duration or clock, or builds any OTIO object or `metadata.p` patch; both drive the one CLI implementation.

### Direct CLI (the implementation both clients drive)

```sh
python3 -m open_timeline.edit /tmp/cafe-cli.json --ops corpus/cafe/ops/trim.json --dry-run --json
python3 -m open_timeline.edit /tmp/cafe-cli.json --ops corpus/cafe/ops/trim.json --json
```

The dry run returned `status: previewed` with the same `changed_ids`, `windows` and `patch` and left the file hash at the basis hash `f8a3418d…` (exit 0). The applied run returned `status: applied` (exit 0) and the file then hashed to `e4fb101f…`, equal to both client outputs. Trimmed inspection: frames 71, 72 and 131 are unchanged (source 95, 24, 83); frame 132 is `C0/picture/gap/trailing` (gap, `[132,144)`) with the music contributor still present. The score is untouched.

### Decoded render results

Renderable example (`examples/renderable/cafe.json`, real PPM and WAV bytes; renders must run with the document in place so locators resolve):

```sh
python3 -m open_timeline.render examples/renderable/cafe.json --range 0..144 --out <basis-out>
python3 -m open_timeline.render <trimmed-renderable-copy> --range 0..144 --out <trimmed-out>
python3 -m open_timeline.render <trimmed-renderable-copy> --range 120..144 --out <range-out>
```

Decoded first-pixel red values (source frame *n* of member A is red *n+1*; black gap is `(0,0,0)`):

| Film frame | Basis render | Trimmed render |
| --- | --- | --- |
| 71 | `(96,0,0)` (source 95) | `(96,0,0)` |
| 72 | `(25,0,0)` (source 24) | `(25,0,0)` |
| 131 | `(84,0,0)` (source 83) | `(84,0,0)` |
| 132 | `(85,0,0)` (source 84) | `(0,0,0)` (black) |
| 143 | `(96,0,0)` | `(0,0,0)` (black) |

The trimmed range render `120..144` agrees with slicing the full trimmed render (frames 120–131 red 73–84, frames 132–143 black). Audio: the rendered WAV files for basis and trimmed cuts are byte-identical; the PCM payload (288000 samples per channel) hashes to `f24419f0892a341c2f7ae975289902ab1f08abc823a4e7581fa9d4354643ad18` in both. Rendering the corpus documents as shipped refuses (`MISSING_MEDIA` for Café; `INVALID_MEDIA` for Winter) (Café: no file for the locator `media/cafe-a.mov`; Winter: its `media/*.json` members are descriptors, not bytes); the renderable example supplies real bytes with rewritten locators and digests only.

### Error cases (verified)

- Stale replay: re-running `trim.json` against the already-trimmed copy returned exit 1, `status: refused`, `patch: null`, empty `changed_ids`, diagnostic `STALE_BASIS` at `film/tracks[0]/items[1]/duration` (expected 72, actual 60); the file was left unchanged.
- Stale expectation: a batch expecting duration 60 against the basis (actual 72) returned exit 1, `STALE_BASIS` (expected 60, actual 72), file unchanged (hash still `f8a3418d…`).
- Ambiguous-by-name target: targeting the display name `Café` instead of a placement path returned exit 1, `AMBIGUOUS_TARGET` at `target` (candidates `C0/picture/u1`, `C0/picture/u2`); a name used as a write target is always refused, even for zero or one match.
- Coherent wrong target (recorded in `examples/portable-edit-demo/RESULTS.md` step 7a, re-run here with `--skip-otio`): trimming `C0/picture/u1` to 60 with a coherent request was `applied`; the demo caught it only by comparing scoped `changed_ids` and patch paths against intent. Callers must check scoped `changed_ids` (and `windows`); `expected_reads` alone cannot distinguish two equal-duration uses (item (i)).
- Strict reader: a duplicate object key and a `NaN` number are each refused with `INVALID_SCHEMA` (exit 1) before any edit; a required unknown producer claim reports `UNSUPPORTED_PRODUCER` at the capability stage, stays inspectable, and refuses render for the affected placement without executing anything.
- OTIO profile CLI (verified here with the hand-serialised profile, stdlib only): `write` (exit 0), `check` prints `valid` (exit 0), `read` round-trips the basis exactly (exit 0); the written `cafe.otio` is byte-identical to `examples/interchange/cafe.otio` (`8ae538e8…`). A flattened export fails `check` as required. Stock-OTIO readback facts in this paragraph and the loss summary come from the recorded demo and trial evidence; stock `opentimelineio` is not installed on this host, so those guarded cases skipped in the replay and were not re-run here.

### Timing and edit vectors

Recorded client measurements (`clients/DECISION.md`; one host, medians of 7 runs, Python 3.13.18, Node v22.23.5, café basis; subprocess figures include process startup):

| Measurement | Median |
| --- | --- |
| Bare `python3 -c pass` | 10.4 ms |
| Bare `node -e ""` | 18.6 ms |
| Direct CLI inspect `--outline` | 53.4 ms |
| Python client inspect outline | 53.8 ms |
| JS client inspect, fresh `node` driver per call | 85.6 ms |
| JS client inspect, long-lived Node host | 52.0 ms |
| Python client single trim batch | 76.4 ms |
| JS client single trim, fresh driver per call | 94.7 ms |
| JS client single trim, long-lived Node host | 73.5 ms |
| Python client 3-operation batched batch | 62.6 ms |
| Python client same 3 operations as 3 singles | 209.1 ms |
| JS client 3-operation batched batch (fresh driver) | 93.1 ms |
| JS client same 3 as 3 singles (fresh driver) | 289.1 ms |
| In-process `inspect.outline()` work alone | 0.39 ms |
| In-process `edit.apply()` trim work alone | 3.48 ms |

The handoff decision is to keep the subprocess CLI for both clients; the timeline work itself is 0.4–3.5 ms and batching, not native bindings, removes the per-process cost per operation. Browser and WASM execution and native bindings remain `not claimed`; a browser product would package the same Python implementation rather than reimplement rules in JavaScript.

This host, this handoff (medians of 7 runs, same host versions): bare `python3 -c pass` 13.9 ms; bare `node -e ""` 20.6 ms; direct CLI inspect `--outline` 68.4 ms; Python client inspect outline 67.0 ms; Python client single trim 86.2 ms; JS inspect fresh driver 100.8 ms; JS trim fresh driver 117.3 ms. The independent trial benchmark on this host (step 6 below) measured Python inspect 70.6 ms, Python batch 84.3 ms, TypeScript inspect 102.8 ms, TypeScript batch 121.0 ms. Single-host figures vary with load; treat them as orders of magnitude, not guarantees.

Edit vectors beyond the Café trim (from the independent consumer trial, `trials/consumer/SCORECARD.md` step 2): trimming Winter interior `W/picture/interior` from 288 to 264 frames reports `changed_ids` `W/picture/departure`, `W/picture/gap/trailing`, `W/picture/interior` (set order), `windows` interior `[192,480)` → `[192,456)` and departure `[480,720)` → `[456,696)`, patch `film/tracks[1]/items[1]/duration` 288 → 264, and edited interior source index 167 at frame 455. Timing vectors are covered by the conformance corpus and clock tests in the full suite (662 passed in the replay above); see `spec/contract.md` Sections 6 and 8 for the exact rules (half-open ranges, one rounding per shared boundary, ties toward later time).

### Independent reader

Implementation: `trials/consumer/consumer.py`, written only from `spec/contract.md` and the published docs; it imports no reference code. The runner `trials/consumer/run_trial.py` drives reference tools only through their CLIs (`python3 -m open_timeline.<module> ...`) and `clients/`, as a user would; no Astrid host is involved. Two bindings to the same code do not prove independent interpretation; this trial is the independent-interpretation witness.

Run for this handoff: `python3 trials/consumer/run_trial.py --workdir /tmp/ocd12-trial-work` (exit 0; the JSON report records `all_passed: true`). All six steps pass: `1-open-validate-outline`, `2-scoped-edit`, `3-render`, `4-interchange-otio`, `5-required-producer`, `6-benchmark`. Details, including consumer windows, interior probes (96 at 192, 192 at 240, body gap at 264, source 0 at 288, 191 at 479), render comparisons (Café 144 frames and trimmed range with zero mismatches; Winter 720 frames on trial-synthesised media with zero mismatches) and stock-OTIO losses, are in `trials/consumer/SCORECARD.md`.

Hosted benchmark facts as recorded in `SCORECARD.md` (different environment): GitHub-hosted `ubuntu-24.04`, Python 3.12.16, Node v22.23.5, run 49061950064 on `15a63aff`, medians of 7 runs: Python inspect 75.4 ms, Python batch 112.3 ms, TypeScript inspect 103.7 ms, TypeScript batch 142.5 ms. Local trial medians in the scorecard: Python 3.13.18, Node v22.23.5, Python inspect 57.7 ms, Python batch 71.3 ms, TypeScript inspect 87.3 ms, TypeScript batch 97.9 ms.

Portable demo: `python3 examples/portable-edit-demo/run_demo.py --skip-otio` on this clone exited 0 with `core_passed=True` (hand edit equals client edit, one-line diff `72→60`, render black exactly on frames 132–143, score identical, stale and replay refusals, strict-reader refusals). The OTIO steps of that demo require stock OTIO 0.18.1 and were skipped here; their recorded results are in `examples/portable-edit-demo/RESULTS.md`.

## Receiving plans

Plans 130 and 102 receive the same immutable manifest and revision: repository `banodoco/teimlein` (public), revision `dadde2024d3c8cc424b31628f237456895d75a9c`, branch `release/18/plan-129`, archive `open-timeline-0.0.0.dev0.tar.gz` SHA-256 `876f5e2f4956c4c8e6065a6dabbb23ab68f318c77ce3724e1658c582b46a8860` (124 files), manifest SHA-256 `c859075ef1c12f34b30fc23433b34a3b886d4d287db9703b21e79534b0e9a97d`, as recorded in `ocd-12-manifest.json` beside this file. The handoff leaves Astrid storage, migration and writes to the receiving plans and their approvals; the acceptance target for the receivers is to explain a frame, submit a guarded trim and undo it through the owning runtime without parsing OTIO metadata; this record shows the explanation (inspect) and the guarded trim with its stale-basis refusal, not undo, which belongs to the receiving runtime.

Each receiving plan may: build on the package from the recorded revision with the build command above; run isolated comparisons against the corpus, examples and clients; and cite the versioned operations, fixtures, timing vectors and loss matrix in this record.

Neither receiving plan may: redistribute the package; publish, tag or release it; merge it to `main`; or treat it as an adopted dependency before an independently obtainable versioned artifact exists. Adoption requires that independently obtainable versioned artifact; publication remains under separate owner authority.

an absent dependency, failed required case, unresolved loss or changed hash keeps the handoff open; reissue the manifest and rerun affected comparisons after any change.

## Not done / owner decisions

- Publication: not done. No tag, upload, registry publication, release or `main` merge. The candidate stays on `release/18/plan-129`.
- Distribution terms: none yet, no publication. Redistribution is not permitted under this handoff.
- Steward and backup release contact: owner, open. They block publication only; a permanent steward and a backup release contact must be recorded before public release (`GOVERNANCE.md`).
- Clean-host replay: ran on the orchestrator container, not a hosted runner (candidate evidence and this handoff replay alike). No workflow runs the full replay; hosted CI coverage is the focused-proof workflow on `ubuntu-24.04` with Python 3.12.
- Stock OpenTimelineIO coverage: optional tests only. Hosted CI skips the guarded stock checks (`importorskip`); stock 0.18.1 readback was recorded locally in throwaway venvs for the demo and trial. On this host stock OTIO is not installed, so the replay recorded it as a skip (not a pass) and the guarded tests skipped.
- Node coverage: Node 22 for the TypeScript client (measured Node v22.23.5). Without Node the TypeScript client claim is unverified for that candidate; a Node-absent skip is not a pass.
- Plan 130 migration and Plan 102 cutover are not part of Plan 129 and are not done by this handoff. Astrid integration, representation migration, authoritative edit-provider and preview cutover, and installed-product parity remain with the receiving plans and their own approvals.
- Deprecation notice, permanent platform commitments beyond the checklist table, and promotion of provisional surfaces (including the `windows` addendum and `teimlein.compose`) to frozen wire remain owner decisions by new freeze; none is taken here.
