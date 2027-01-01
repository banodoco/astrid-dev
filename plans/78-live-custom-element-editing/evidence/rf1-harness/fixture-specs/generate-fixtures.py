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
  --selftest
           Offline. Drive every finding in `check()` with a mutant plan (and the
           CLI with a mutant spec) and prove each one is reachable — a check that
           cannot fail reports `bad`. Runs anywhere; spends nothing.

Usage
  python3 generate-fixtures.py --fixture moderate --plan
  python3 generate-fixtures.py --fixture seed --plan
  python3 generate-fixtures.py --fixture heavy --plan
  python3 generate-fixtures.py --selftest
  # on the pinned tuple, after the A.0a install:
  python3 generate-fixtures.py --fixture moderate --apply --project le4-small1 --timeline small1
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRACKS = 4
DURATION_TOLERANCE = 0.05  # seconds; the specs record durations to one decimal

# spec file per fixture; the seed block lives inside moderate.json
SPEC_FILES = {"moderate": "moderate.json", "heavy": "heavy.json", "seed": "moderate.json"}


def load_spec(fixture: str) -> dict:
    path = HERE / SPEC_FILES[fixture]
    spec = json.loads(path.read_text())
    # The fixture's own id travels with its spec: it is what keeps one fixture's
    # commit key apart from another's (`fixture_key`), so two fixtures applied to
    # the same project and timeline cannot silently become one.
    spec["fixture_id"] = fixture
    if fixture == "seed":
        seed = dict(spec["seed"])
        seed.setdefault("name", spec["name"])
        seed.setdefault("timeline", spec["timeline"])
        seed.setdefault("shots", 1)  # fixture-specs/README: seed = 4 clips, 1 shot
        seed["fixture_id"] = fixture
        return seed
    return spec


def build_plan(spec: dict, tracks: int = TRACKS) -> dict:
    """Even clip placement across the run's duration, split into the recorded shots.

    A non-positive clip or shot count is a spec defect, not a crash: it yields an
    empty plan so `check()` reports it as a finding instead of raising here.
    """
    clips, shots = int(spec["clips"]), int(spec["shots"])
    duration = float(spec["duration_seconds"])
    out = []
    if clips > 0 and shots > 0:
        step = duration / clips
        per_shot = clips // shots + (1 if clips % shots else 0)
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
        "fixture_id": spec.get("fixture_id"),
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
    rows = plan["plan"]
    if len(rows) != n:
        bad.append(f"planned {len(rows)} clips, spec says {n}")
    got_shots = len({c["shot"] for c in rows})
    if got_shots != shots:
        bad.append(f"planned {got_shots} shots, spec says {shots}")
    if shots > n:
        bad.append(f"spec has {shots} shots for {n} clips")
    for key in ("clips", "shots", "duration_seconds"):
        if key not in spec:
            bad.append(f"spec is missing '{key}'")
    if not rows:
        # Report and stop: every finding below indexes the last row.
        bad.append("spec produced no clips")
        return bad
    end = rows[-1]["start_seconds"] + rows[-1]["hold_seconds"]
    if abs(end - plan["duration_seconds"]) > DURATION_TOLERANCE:
        bad.append(f"clips end at {end:.3f}s, spec duration is {plan['duration_seconds']}s")
    used = {c["track"] for c in rows}
    if n >= plan["tracks"] and len(used) != plan["tracks"]:
        bad.append(f"round-robin used {sorted(used)}, expected {plan['tracks']} tracks")
    starts = [c["start_seconds"] for c in rows]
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


def fixture_key(plan: dict, project: str, timeline: str) -> str:
    """The fixture commit's idempotency key — one fixture, one key.

    `Timeline.commit` replays an acknowledged keyed commit without re-evaluating
    the function passed to it (`commit()` -> `sync.resolve_acknowledged`), so a
    key two fixtures share would silently land the first and skip the second:
    run-sheet A.3 runs the heavy fixture first and the moderate one after, on one
    stack, and the row would then prove the wrong fixture. The fixture's own id
    is part of the key so a shared key is not reachable.
    """
    fixture = plan.get("fixture_id") or plan.get("fixture") or "fixture"
    return f"{project}-{timeline}-{fixture}-fixture-v1"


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

    r = tl.commit(seed, label=f"Build {plan.get('fixture_id') or plan['fixture']} fixture",
                  idempotency_key=fixture_key(plan, project, timeline))
    print("ok", r.get("ok"), "receipt", r.get("receipt", {}).get("receipt_id"),
          "head", r.get("data", {}).get("accepted_revision_id"))
    return 0 if r.get("ok") else 1


def selftest() -> int:
    """Offline: prove every finding in `check()` is reachable and the CLI fails loudly.

    Each case mutates a real plan (or a real spec file) and requires the named
    finding; a check that cannot fire reports `bad`. A check that raises instead
    of reporting is a finding too, so the empty-plan path cannot hide an
    IndexError. No tuple, browser, agent or network is touched.
    """
    global HERE  # the CLI reads its specs from HERE; the mutant run points it elsewhere

    passed = failed = 0

    def report(good: bool, what: str) -> None:
        nonlocal passed, failed
        if good:
            passed += 1
            print(f"ok    {what}")
        else:
            failed += 1
            print(f"bad   {what}")

    def findings(mutate) -> list[str]:  # noqa: ANN001 - tiny local helper
        plan = build_plan(load_spec("moderate"))
        mutate(plan)
        try:
            return check(plan)
        except Exception as exc:  # a check that cannot run is not a finding
            return [f"check() raised {type(exc).__name__}: {exc}"]

    def reached(needle: str, mutate, what: str) -> None:  # noqa: ANN001
        bad = findings(mutate)
        report(any(needle in b for b in bad), f"{what} → {needle!r} (got: {bad})")

    # The recorded counts are the only values the committed evidence fixes; a spec
    # that drifted from them, or a check that cannot fire, must show up here.
    for fx, clips, shots in (("seed", 4, 1), ("moderate", 40, 3), ("heavy", 136, 8)):
        p = build_plan(load_spec(fx))
        report(check(p) == [] and (p["clips"], p["shots"]) == (clips, shots),
               f"{fx} spec: consistent, no findings, recorded {clips} clips / {shots} shots")

    # One fixture, one key. `Timeline.commit` replays an acknowledged keyed commit
    # without re-evaluating its function, so fixtures sharing a key on one
    # project/timeline would silently collapse into the first one that landed —
    # run-sheet A.3 orders exactly that sequence on one stack.
    keys = {fx: fixture_key(build_plan(load_spec(fx)), "le4-small1", "small1")
            for fx in ("seed", "moderate", "heavy")}
    report(len(set(keys.values())) == len(keys),
           "each fixture has its own idempotency key "
           f"({', '.join(f'{k}={v}' for k, v in sorted(keys.items()))})")
    report(keys["moderate"] == "le4-small1-small1-moderate-fixture-v1",
           "the key pins the project, the timeline and the fixture")

    reached("clips, spec says", lambda p: p["plan"].append(dict(p["plan"][-1])),
            "one more planned clip than the spec names")
    reached("shots, spec says", lambda p: p.__setitem__("shots", p["shots"] + 2),
            "spec shot count changed under the plan")
    reached("shots for", lambda p: p.__setitem__("shots", p["clips"] + 1),
            "more shots than clips")
    reached("clips end at", lambda p: p.__setitem__("duration_seconds", p["duration_seconds"] + 10),
            "duration disagrees with the last clip")
    reached("round-robin used", lambda p: [c.__setitem__("track", "titles-1") for c in p["plan"]],
            "every clip on one track")
    reached("spec is missing", lambda p: p["spec"].pop("duration_seconds"),
            "spec has no duration_seconds")
    reached("produced no clips", lambda p: p.__setitem__("plan", []),
            "empty plan (a finding, not an IndexError)")
    reached("not monotonic", lambda p: p["plan"].__setitem__(1, {**p["plan"][1], "start_seconds": -1.0}),
            "a clip start out of order")

    # The CLI path end to end: a real spec passes with rc 0, and a spec whose own
    # counts disagree fails with rc 1 naming the finding.
    def run_cli(argv: list[str]) -> tuple[int, str]:
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                rc = main(argv)
        except Exception as exc:
            return 99, buf.getvalue() + f"{type(exc).__name__}: {exc}"
        return rc, buf.getvalue()

    real_here = HERE
    with tempfile.TemporaryDirectory() as td:
        for f in sorted(set(SPEC_FILES.values())):
            shutil.copy(real_here / f, Path(td) / f)
        HERE = Path(td)
        try:
            for fx in sorted(SPEC_FILES):
                rc, out = run_cli(["--fixture", fx, "--plan"])
                report(rc == 0 and "spec check: OK" in out,
                       f"CLI --plan {fx}: rc 0 + 'spec check: OK'")
            spec = json.loads((Path(td) / "moderate.json").read_text())
            spec["shots"] = spec["clips"] + 1
            (Path(td) / "moderate.json").write_text(json.dumps(spec))
            rc, out = run_cli(["--fixture", "moderate", "--plan"])
            report(rc == 1 and "FAIL: " in out and "shots" in out,
                   "CLI --plan with a self-disagreeing spec: rc 1 + FAIL line")
            spec["clips"] = 0
            (Path(td) / "moderate.json").write_text(json.dumps(spec))
            rc, out = run_cli(["--fixture", "moderate", "--plan"])
            report(rc == 1 and "FAIL: spec produced no clips" in out,
                   "CLI --plan with clips 0: rc 1 + 'spec produced no clips' (no ZeroDivisionError)")
        finally:
            HERE = real_here

    print(f"generate-fixtures selftest: {passed} assertions, {failed} bad")
    if failed:
        print("generate-fixtures selftest: FAILED")
        return 1
    print("generate-fixtures selftest: OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fixture", default="moderate", choices=sorted(SPEC_FILES))
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="offline plan + spec check")
    mode.add_argument("--apply", action="store_true", help="commit through the SDK")
    mode.add_argument("--selftest", action="store_true",
                      help="offline: prove every spec check can fail")
    ap.add_argument("--project", default=os.environ.get("LE4_PROJECT"))
    ap.add_argument("--timeline", default=os.environ.get("LE4_TIMELINE"))
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()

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
