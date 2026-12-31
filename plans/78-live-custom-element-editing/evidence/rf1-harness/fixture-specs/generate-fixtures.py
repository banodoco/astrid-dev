#!/usr/bin/env python3
"""RF.1 fixture generator — spec-driven, `$0` CPU prep (it executes no proof).

Owner: `molten-workspace-orchestrator`, Lead ruling `R19-MW-RF1-HARNESS-OWNER`.
The recorded RF.1 generator was machine-local (`/root/codex/le4/fixture/`,
`/root/codex/le4/run4/fixture/`) and is not in the repo. This is the
repo-resident replacement, adapted from Plan 77's generator
(`plans/77-saving-holds-on-a-heavy-timeline/evidence/2026-11-23-head-busy/generate.py`),
which is the same commit shape: one `Timeline.open(...)` plus one `tl.commit(...)`.

Recorded in the specs beside this file (the only values the committed evidence fixes):
clip count, shot count, total duration, motion-clip count, the title window, the
seed identity.
Derived here: per-clip placement (even spacing across the run's duration,
round-robin over four title tracks) and per-clip ids.
`PIN AT FREEZE`: the exact per-clip geometry of the recorded runs is not in the
repo, so this reproduces the spec's counts, shots and duration — not the run's
individual start/hold values. Re-pin any value the freeze-day evidence fixes.

Modes
  --plan   Offline. Read the spec, build the commit plan, print it and check it
           against the spec (clips, shots, duration, tracks, title window).
           Runs anywhere; spends nothing.
  --apply  On the pinned tuple only. `Timeline.open(project, timeline)` then one
           `tl.commit(...)` that creates the fixture's titles, through the
           installed Astrid SDK (the freeze-day isolated stack).

Usage
  python3 generate-fixtures.py --fixture moderate --plan
  python3 generate-fixtures.py --fixture seed --plan
  python3 generate-fixtures.py --fixture heavy --plan
  # on the pinned tuple, after the A.0a install:
  python3 generate-fixtures.py --fixture moderate --apply --project le4-small1 --timeline small1
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRACKS = 4
DURATION_TOLERANCE = 0.05  # seconds; the specs record durations to one decimal

# spec file per fixture; the seed block lives inside moderate.json
SPEC_FILES = {"moderate": "moderate.json", "heavy": "heavy.json", "seed": "moderate.json"}


def load_spec(fixture: str) -> dict:
    path = HERE / SPEC_FILES[fixture]
    spec = json.loads(path.read_text())
    if fixture == "seed":
        seed = dict(spec["seed"])
        seed.setdefault("name", spec["name"])
        seed.setdefault("timeline", spec["timeline"])
        seed.setdefault("shots", 1)  # fixture-specs/README: seed = 4 clips, 1 shot
        return seed
    return spec


def build_plan(spec: dict, tracks: int = TRACKS) -> dict:
    """Even clip placement across the run's duration, split into the recorded shots."""
    clips, shots = int(spec["clips"]), int(spec["shots"])
    duration = float(spec["duration_seconds"])
    step = duration / clips
    per_shot = clips // shots + (1 if clips % shots else 0)
    out = []
    for i in range(clips):
        out.append(
            {
                "id": f"panel-{i + 1:03d}",
                "label": f"SYNTHETIC PANEL {i + 1:03d}",
                "start_seconds": round(i * step, 3),
                "hold_seconds": round(step, 3),
                "track": f"titles-{i % tracks + 1}",
                "shot": min(i // per_shot, shots - 1),
            }
        )
    return {
        "fixture": spec.get("name"),
        "timeline": spec.get("timeline"),
        "clips": clips,
        "shots": shots,
        "duration_seconds": duration,
        "tracks": tracks,
        "spec": spec,
        "plan": out,
    }


def check(plan: dict) -> list[str]:
    """Fail loudly on any spec/arithmetic inconsistency, so a bad spec is caught offline."""
    bad: list[str] = []
    spec = plan["spec"]
    n, shots = plan["clips"], plan["shots"]
    if len(plan["plan"]) != n:
        bad.append(f"planned {len(plan['plan'])} clips, spec says {n}")
    got_shots = len({c["shot"] for c in plan["plan"]})
    if got_shots != shots:
        bad.append(f"planned {got_shots} shots, spec says {shots}")
    if shots > n:
        bad.append(f"spec has {shots} shots for {n} clips")
    end = plan["plan"][-1]["start_seconds"] + plan["plan"][-1]["hold_seconds"]
    if abs(end - plan["duration_seconds"]) > DURATION_TOLERANCE:
        bad.append(f"clips end at {end:.3f}s, spec duration is {plan['duration_seconds']}s")
    used = {c["track"] for c in plan["plan"]}
    if n >= plan["tracks"] and len(used) != plan["tracks"]:
        bad.append(f"round-robin used {sorted(used)}, expected {plan['tracks']} tracks")
    for key in ("clips", "shots", "duration_seconds"):
        if key not in spec:
            bad.append(f"spec is missing '{key}'")
    if not plan["plan"]:
        bad.append("spec produced no clips")
    starts = [c["start_seconds"] for c in plan["plan"]]
    if starts != sorted(starts):
        bad.append("clip starts are not monotonic")
    return bad


def print_plan(plan: dict) -> None:
    spec = plan["spec"]
    print(f"fixture  {plan['fixture']}   timeline {plan['timeline']}")
    print(
        f"clips {plan['clips']}   shots {plan['shots']}   "
        f"duration {plan['duration_seconds']}s   tracks {plan['tracks']}"
    )
    if "motion_clips_in_order" in spec:
        print(f"motion clips in timeline order: {spec['motion_clips_in_order']} "
              f"(placed by the freeze-day pack step A.0b, not by this generator)")
    if "title_window" in spec:
        print(f"title window: {json.dumps(spec['title_window'])}")
    if "seed" in spec:
        print(f"seed: {json.dumps(spec['seed'])}")
    rows = plan["plan"]
    # Elide only when a real gap exists: a short plan prints every row once, never a
    # duplicated boundary row (head[:3] and tail[-2:] overlap below six rows).
    if len(rows) > 5:
        head, tail = rows[:3], rows[-2:]
    else:
        head, tail = rows, []
    for c in head:
        print("  {id}  {label}  at {start_seconds}s  hold {hold_seconds}s  "
              "{track}  shot {shot}".format(**c))
    if tail:
        print(f"  … {len(rows) - len(head) - len(tail)} more clips …")
    for c in tail:
        print("  {id}  {label}  at {start_seconds}s  hold {hold_seconds}s  "
              "{track}  shot {shot}".format(**c))


def apply_plan(plan: dict, project: str, timeline: str) -> int:
    """Create the fixture through the installed Astrid SDK — pinned tuple only."""
    try:
        from astrid.sdk.timeline.api import Timeline  # noqa: PLC0415
    except ImportError as exc:  # pragma: no cover - freeze-day stack only
        print(f"astrid SDK not importable ({exc}); run --plan offline or run --apply "
              f"on the A.0a isolated stack", file=sys.stderr)
        return 2
    tl = Timeline.open(project, timeline)

    def seed(t) -> None:  # noqa: ANN001 - SDK session type
        for c in plan["plan"]:
            t.add_text(c["label"], at=c["start_seconds"], hold=c["hold_seconds"],
                       track=c["track"], id=c["id"])

    r = tl.commit(seed, label=f"Build {plan['fixture']} fixture",
                  idempotency_key=f"{project}-{timeline}-fixture-v1")
    print("ok", r.get("ok"), "receipt", r.get("receipt", {}).get("receipt_id"),
          "head", r.get("data", {}).get("accepted_revision_id"))
    return 0 if r.get("ok") else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fixture", default="moderate", choices=sorted(SPEC_FILES))
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="offline plan + spec check")
    mode.add_argument("--apply", action="store_true", help="commit through the SDK")
    ap.add_argument("--project", default=os.environ.get("LE4_PROJECT"))
    ap.add_argument("--timeline", default=os.environ.get("LE4_TIMELINE"))
    args = ap.parse_args(argv)

    spec = load_spec(args.fixture)
    plan = build_plan(spec)
    problems = check(plan)
    print_plan(plan)
    if problems:
        for p in problems:
            print(f"FAIL: {p}", file=sys.stderr)
        return 1
    print(f"spec check: OK ({plan['clips']} clips, {plan['shots']} shots, "
          f"{plan['duration_seconds']}s)")
    if args.apply:
        if not args.project or not args.timeline:
            print("--apply needs --project and --timeline (or LE4_PROJECT/LE4_TIMELINE)",
                  file=sys.stderr)
            return 2
        return apply_plan(plan, args.project, args.timeline)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
