# PK-7 independent author trial — a fresh author on an installed fixture

25 December 2026 · [Plan 142](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md) · [Card check](card-check.md) · [Lane brief](../../../releases/18/briefs/steerable-motion.md)

This file records one scripted authoring trial using a local test install of `astrid-agent`
at Plan 142's head, its author guide and an empty workspace. The author's journey is driven
only through the product's public command line, `python3 -m astrid.core.pack.cli`, which the
[author guide](https://github.com/banodoco/astrid-agent/blob/30037577815eeed2eafc40adaa2ad6bbe1a78cd6/docs/packs/workflow-authoring.md)
tells an author to run. The packs the author writes import no `astrid.core` module, and the
trial scans them to prove it. The one Python-API touch is a separate **observation probe**
that is harness instrumentation, not author code: the installed product has no public
command for the relationship view, the capability preflight or running a pack action, so the
harness reads them through a product-side subprocess (the same API the product's own tests
use). That limit is stated again below. The record does not independently establish
everything the scripted author read, so this is a scripted trial, not a human one. No App
transport or production pin was tested.
The trial is replayed by
[`independent_author/run_trial.py`](independent_author/run_trial.py) and its raw session is
[`independent_author/transcript.json`](independent_author/transcript.json)
(`sha256:13f79cbb090eecc272332825d3afec66efbfc5373be8a1ce3efeed510a452ae2`).
[`test_independent_author.py`](test_independent_author.py) pins both files.

## Verdict in one paragraph

The author discovered a point, scaffolded and then rewrote a contribution of their own
name and value, wrote a caller and an optional colour service, ran the toolkit's `swatch`
command on both hosts, was refused with a fix for a deliberate bad API version, was
diagnosed — with both paths and a suggested name — for reusing one contribution key
across two points, was refused actionably when the colour service was withheld, and drove
install, update, rollback and removal through the public `add`, `update`, `rollback` and
`remove` commands. The update changed the recorded contribution declarations and rollback
restored them. Every one of the 40 recorded checks passed. The author's only Python
file, `chroma/actions/swatch.py`, imports `hashlib`, `json`, `os`, `pathlib`, `struct` and
`zlib`: no authored file imports a private astrid.core module. The two hosts rendered
different swatches (160 and 184 bytes). The installed caption swatch was rendered again
after every lifecycle step: the rendered swatch changed on update
(`sha256:ff14c61a…` → `sha256:406a7e8d…`, 160 → 139 bytes, colours
`#0b3d91 #f2c14e #e8e8e8` → `#123456 #abcdef`) and rollback restored the rendered swatch
byte for byte (`sha256:ff14c61a…` again). Removal left no contribution behind and the
caption palette and the swatch command kept working; and neither host pack's digest moved.
The contribution is not a copy of the guide's example: the guide's video example is
a provider for `h3_av.provider`, while this trial authors a colour toolkit for two
non-video hosts under names the author chose (`chroma`, `chroma_caption`, `chroma_chart`,
`caption_tool`, `chart_tool`, `caption_call`, `colorsvc`).

## Tested pins

| What | Pin |
| --- | --- |
| This workspace (`astrid-dev`, `task/142/PK-7`) | `7cc0ea7b6e589975178d6ca0a922cb6af403a970` (base; the trial changes no product file) |
| Product under test (`astrid-agent`, `release/19/plan-142`) | `30037577815eeed2eafc40adaa2ad6bbe1a78cd6` (`300375778`, detached; carries Plan 47's `portable_alpha` and `portable_beta` installed fixtures) |
| Runtime (`astrid-runtime`) | `b9cf378a0bb19cfc27d50a97aa685a404372847e` |
| VibeComfy | `d9cdf4dd753df61619ce420feb77793715e5018b` |
| Lifecycle | `f96b87bf6f685acba8b2874c79c24f6f80afb066` |
| Python | `3.13.18` |

The install is the lane's approved one: the installed environment beside the product
checkout holds the venv, the fetched Runtime and VibeComfy, and the pinned Python. The
author ran only the installed interpreter, `python3 -m astrid.core.pack.cli …` and the
installed package; `ASTRID_PACKS_PATH` was never set, so discovery came from the pack
root the author passed.

## The world the author built

| Pack | Role | Declares |
| --- | --- | --- |
| `caption_tool` | non-video host | point `caption_tool.palette`, api 1..2, effects `none, read`, data protocol |
| `chart_tool` | non-video host | point `chart_tool.palette`, same contract |
| `chroma` | toolkit | action `swatch` (`chroma.swatch`), a deterministic PNG per named host palette |
| `chroma_caption` | contribution | key `caption_palette` under `caption_tool.palette` |
| `chroma_chart` | optional adapter | key `chart_palette` under `chart_tool.palette` |
| `caption_call` | caller | public calls `chroma.swatch palette.render` v1 and `colorsvc.lookup palette.lookup` v1; its own `caller_palette` fallback |
| `colorsvc` | optional service | the `palette.lookup` operation the caller asks for |

## Process and observations

Every command below was run in the trial workspace; the full stdout is in the transcript.

1. **Discover.** `python3 -m astrid.core.pack.cli inspect caption_tool --point caption_tool.palette`
   printed the contract (`owner: caption_tool`, `api: 1..2`, `effects: none, read`,
   `protocol: data`) and pointed at `docs/packs/workflow-authoring.md#start-here`.
2. **Scaffold.** `python3 -m astrid.core.pack.cli new chroma_caption --point caption_tool.palette --key caption_palette`
   wrote `extensions/caption_tool.palette/caption_palette.yaml` and added `caption_tool` to
   `dependencies.packs`. The author then replaced the starter manifest with a data-only one
   (no action) and gave the contribution their own values — `label: harbour`,
   `colors: ["#0b3d91", "#f2c14e", "#e8e8e8"]`.
3. **Bad API version.** Setting `api: 7` made `validate ./chroma_caption --point caption_tool.palette`
   refuse: `api: targets caption_tool.palette api 7; this Astrid supports 1..2; fix: set api
   to a supported version (1..2)`. Restoring `api: 2` printed `valid:`.
4. **Caller and absent service.** `caption_call` declares both calls; `colorsvc` exists in
   the workspace but is *not* admitted. `preflight` for `colorsvc.lookup palette.lookup` v1
   returned `status: unavailable`, `installed: false` and the remedy
   `no admitted pack 'colorsvc'` → `ask for one of: …`. Both palette contributions stayed
   listed and active.
5. **Relationships.** The view listed `chroma_caption.caption_palette` under
   `caption_tool.extended_by`, `chroma_chart.chart_palette` under `chart_tool.extended_by`,
   the caller's two calls, and no problems.
6. **Identical keys.** Reusing the filename key `caption_palette` under `chart_tool.palette`
   produced `repeated_key` naming both declaration paths and the fix
   `rename one contribution file; for example caption_tool_caption_palette`.
7. **Swatch.** The host discovered `chroma.swatch` and ran it for both palettes:
   caption `sha256:ff14c61a…` (160 bytes), chart `sha256:ff4fbce0…` (184 bytes) — different
   host output, each with a `chroma_swatch` receipt.
8. **Disable.** `[extensions] disable = ["chroma_chart.chart_palette"]` in
   `<project>/.astrid/config.toml` reported the adapter as `disabled` with the fix to remove
   it from that list, left the caption palette `active`, and re-enabling restored it.
9. **Update, rollback, removal.** Five packs were installed from one Git origin with
   `add --source … --pack-id … --subpath … --revision … --yes`. After each step the
   installed `chroma.swatch` was run again through the host for the caption palette.
   `update --pack chroma_caption=packs/chroma_caption` moved `colors` to
   `["#123456", "#abcdef"]` and the rendered swatch changed (`ff14c61a…` →
   `406a7e8d…`, 160 → 139 bytes); `rollback --pack chroma_caption` restored the first
   declarations exactly and the swatch returned to `ff14c61a…` at 160 bytes; removing
   `chroma_chart` and `chart_tool` left only `chroma_caption.caption_palette`, and the
   installed `chroma.swatch` still produced the same 160-byte swatch. `caption_tool` and
   `chart_tool` digests were `46e4a931…` and `f1b381ec…` before and after — **unchanged host
   digest**.

## What this proves, and what it does not

Recorded here: discovery, a novel contribution, a caller, an absent colour service, two
different swatches, the identical-key diagnosis, the deliberate bad API version, disable,
changed and restored contribution declarations, clean removal and an unchanged host digest.
Two PK-7 acceptance requirements that the 17 December trial left open are now met:

- **Public interfaces only, in the author's own code.** The author's journey is the public
  `astrid.core.pack.cli` commands; the `public-interfaces` step parses every `.py` file the
  author wrote and the check "no authored file imports a private astrid.core module"
  passes with `violations: []` and no `astrid` import at all. The 17 December trial imported
  `astrid.core.pack.{relationships,identity,transaction,capabilities}` and
  `astrid.core.execution.generic_host` directly; the lifecycle now goes through
  `add`, `update`, `rollback` and `remove`.
- **The rendered swatch changed and was restored.** The installed caption swatch was run
  again before the update, after it and after rollback: the rendered swatch changed on
  update and rollback restored the rendered swatch to the identical digest and colours
  (the checks "the rendered swatch changed on update" and "rollback restored the rendered
  swatch").

Limit on the first claim: the claim covers the author's own code and the author's commands.
The harness's observation probe still imports `astrid.core.extensions`, `…pack.relationships`,
`…pack.capabilities` and `…execution.generic_host` in its own subprocess, because this
product exposes no public command for the relationship view, the preflight or running a
pack action. The probe only observes; it writes no pack and runs no author code beyond the
toolkit's own swatch action. An author who needs those answers has no public command for
them in this product, which is a finding rather than a pass.

Not proved here, and left to the card's dependants: the App transport and the Runtime
connection (PK-9-runtime, PK-9-agent, PK-9-app and PK-3), the production pins and bundled sources (PK-10), the installed
Steerable Motion contract itself, and any live GPU or generation path. The trial is a
CPU-only, fixture-only session: no host source was edited and no contribution code was
imported by the relationship view. The author is scripted, not a separate human or
model session.

## Reproduce

```bash
bash scripts/worker-env/agent-setup.sh            # the approved local test install
<installed venv>/bin/python plans/142-pack-relationships/evidence/independent_author/run_trial.py \
  --product <astrid-agent checkout> --workspace <empty dir> --out <transcript.json> --fresh
python3 -m unittest plans/142-pack-relationships/evidence/test_independent_author.py
```

`run_trial.py` prints one line per check and writes the transcript; it exits non-zero if
any check fails. The committed transcript is the session recorded above, with the throwaway
workspace and product paths replaced by `<workspace>` and `<product>`.
