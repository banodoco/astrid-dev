# PK-7 independent author trial — a fresh author on an installed fixture

17 December 2026 · [Plan 142](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md) · [Card check](card-check.md) · [Lane brief](../../../releases/18/briefs/steerable-motion.md)

This file records one scripted authoring trial using a local test install of `astrid-agent`,
its author guide and an empty workspace. The worker was a fresh dispatch, but the retained
record does not independently establish everything it read. The trial directly imports
installed `astrid.core` modules, including transaction helpers; it does not establish an
author journey using only public interfaces. No App transport or production pin was tested.
The trial is replayed by
[`independent_author/run_trial.py`](independent_author/run_trial.py) and its raw session is
[`independent_author/transcript.json`](independent_author/transcript.json)
(`sha256:0a832a1ad303b74d41a6c48186441ea0f5854338524b0ed31664b3160633b011`).
[`test_independent_author.py`](test_independent_author.py) pins both files.

## Verdict in one paragraph

The author discovered a point, scaffolded and then rewrote a contribution of their own
name and value, wrote a caller and an optional colour service, ran the toolkit's `swatch`
command on both hosts, was refused with a fix for a deliberate bad API version, was
diagnosed — with both paths and a suggested name — for reusing one contribution key
across two points, was refused actionably when the colour service was withheld, and drove
the real transaction through install, update, rollback and removal. Every one of the 35
recorded checks passed. The two hosts rendered different swatches. The update changed the
recorded contribution declarations and rollback restored them; the trial did not rerun the
rendered swatch after update and rollback. Removal left no contribution behind and
the caption palette and the swatch command kept working; and neither host pack's digest
moved. The contribution is not a copy of the guide's example: the guide's video example is
a provider for `h3_av.provider`, while this trial authors a colour toolkit for two
non-video hosts under names the author chose (`chroma`, `chroma_caption`, `chroma_chart`,
`caption_tool`, `chart_tool`, `caption_call`, `colorsvc`).

## Tested pins

| What | Pin |
| --- | --- |
| This workspace (`astrid-dev`, `task/142/PK-7`) | `613bfe4c9c9c03349243f6462778ea60b4ded416` (base; the trial changes no product file) |
| Product under test (`astrid-agent`, `release/18/plan-142`) | `ddbc9e7c4e8ea307d92ce762b6a612f2a43f0a3b` |
| Runtime (`astrid-runtime`) | `35a1cda7701f0b58f0bc012efaac2e80ffb4577b` |
| VibeComfy | `ebce92abb03a5f669ccbaf33cb96c39528bd800d` |
| Lifecycle | `9f88ef7640bc664f697112d966ecefa123d44340` |
| Python | `3.13.5` |

The install is the lane's approved one: `bash scripts/worker-env/agent-setup.sh` builds
`astrid-agent.env` (venv, fetched Runtime and VibeComfy, pinned Python). The author ran
only the installed interpreter, `python3 -m astrid.core.pack.cli …` and the installed
package; `ASTRID_PACKS_PATH` was never set, so discovery came from the pack root the
author passed.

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
9. **Update, rollback, removal.** Five packs were installed from one Git origin through
   `install_group`. Updating `chroma_caption` to `colors: ["#123456", "#abcdef"]` changed
   the recorded declarations; `rollback_group` restored the first declarations exactly; removing
   `chroma_chart` and `chart_tool` left only `chroma_caption.caption_palette`, and the
   installed `chroma.swatch` still produced the same 160-byte swatch. `caption_tool` and
   `chart_tool` digests were `a29633fa…` and `b3cf6cd9…` before and after — **unchanged host
   digest**.

## What this proves, and what it does not

Recorded here: discovery, a novel contribution, a caller, an absent colour service, two
different swatches, the identical-key diagnosis, the deliberate bad API version, disable,
changed and restored contribution declarations, clean removal and an unchanged host digest.
The record does not prove that an independent author used only the public author guide,
or that rendered output changed and was restored across update and rollback. Those PK-7
acceptance requirements remain open.

Not proved here, and left to the card's dependants: the App transport and the Runtime
connection (PK-9-runtime, PK-9-agent, PK-9-app and PK-3), the production pins and bundled sources (PK-10), the installed
Steerable Motion contract itself, and any live GPU or generation path. The trial is a
CPU-only, fixture-only session: no host source was edited and no contribution code was
imported by the relationship view.

## Reproduce

```bash
bash scripts/worker-env/agent-setup.sh            # the approved local test install
python3 plans/142-pack-relationships/evidence/independent_author/run_trial.py \
  --product <astrid-agent checkout> --workspace <empty dir> --out <transcript.json> --fresh
python3 -m unittest plans/142-pack-relationships/evidence/test_independent_author.py
```

`run_trial.py` prints one line per check and writes the transcript; it exits non-zero if
any check fails. The committed transcript is the session recorded above, with the throwaway
workspace and product paths replaced by `<workspace>` and `<product>`.
