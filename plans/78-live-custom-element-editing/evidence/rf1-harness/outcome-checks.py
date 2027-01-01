#!/usr/bin/env python3
"""RF.1 offline recomputation of the run-sheet's 14 A.1/A.3 outcome checks.

Owner: `molten-workspace-orchestrator`, Lead ruling `R19-MW-RF1-HARNESS-OWNER`.
The run-sheet names the 14 booleans and their source of record
(`plans/78-live-custom-element-editing/evidence/live-proof-final/outcome-small1.json`)
but `outcome-small1.json` is the *accepted run's* output: a freeze-day witness
reading its `checks` object records the accepted run's result, not the freeze
run's. This runner recomputes the 14 booleans from a run's **own** reads, so a
freeze run is gated on its own evidence.

The three reads (all JSON, no network, no Runtime, no browser, no GPU):

  --receipt  the run's accepted commit response
             (`receipt.result.commands` / `.steps` / `.accepted_*` / `.previous_*`
              / `.canonical_document.internal_timeline_revisions[0].payload.clips`)
  --history  the run's post-commit history read: `[{revision_id, publication_id}, …]`
  --refs     the run's admitted-live-refs read: `{id: {packId, id, revision, kind}}`

"The seed" is not a fourth read. The run committed no separate seed read: its own
read of the four pre-existing clips is embedded in the accepted response as the
last `doc.patch` command's `expect["…/source::clips"].value` (state `present`),
which is that command's pre-image. Checks 10 and 11 compare the post-state
against it, and they compare fields no command writes for the clips they name
(`id`/`at`/`hold`; and the control clip's whole entry), so the pre-image of the
sixth command is the same evidence as the pre-image of the first.

Definitions refined here, and why (each is derived only from the three reads):

  * `new_row_is_receipt` reads the accepted publication id from the response's own
    names for it, because `receipt.result` has no `accepted_publication_id` key:
    the response names the accepted publication as the receipt's own id
    (`receipt.receipt_id`) and mirrors it in its data block
    (`data.accepted_publication_id`). The two must agree; the check then requires
    the last history row's `publication_id` to equal that one value.
  * `one_new_history_row` also requires the parent row to be *named once*: "exactly
    one row after the row whose `publication_id` equals the receipt's
    `previous_publication_id`" is satisfied by a read that lists the parent twice
    (one copy has exactly one row after it). The read must identify one parent.
  * `prior_rows_still_present_in_order` can only assert what the history read
    shows: the row immediately preceding the added row carries the receipt's
    `previous_publication_id`/`previous_revision_id`, and the rows before it are
    pairwise distinct and carry neither the parent's nor the accepted identity (no
    row rewritten into another's place, no row replaced by the parent/accepted
    row). Three reads cannot prove a row was never dropped from further back;
    re-deriving that needs the pre-commit history read this run did not commit.
  * `one_title_NEW_TITLE_1_at_10_hold_1_5` reads the added title from the single
    `list.insert` on `clips` in the response's `doc.patch` commands, and then
    requires the post-state to carry exactly one clip equal to it — the command
    and the document must agree, one is not taken on trust for the other.
  * `control_unchanged_vs_seed` compares canonical JSON (`sort_keys=True`), so
    key order in either read cannot change the result.

Exit codes:
  0  all 14 checks are true (and, with `--expect`, the accepted vector agrees)
  3  at least one check is false — a witness gates on `rc != 0`
  4  `--expect` names a value that differs (the recomputation itself had none false)
  2  usage

Modes:
  --receipt R --history H --refs F [--out O] [--expect E]
        Recompute and print the document (JSON, pure — it pipes) shaped like
        `outcome-small1.json`. `--out` also writes it. `--expect` also compares
        `checks` to E's and names every check that differs. Every human line (the
        OK summary and every FAIL) goes to stderr, so stdout is the document.
  --selftest
        Offline. Run the recomputation on the committed accepted vector, require
        the 14 names and all-true, require the recomputed document to equal the
        committed `outcome-small1.json` on every key it carries, then drive one
        mutation per check (and a few per-clause extras) and require each to flip
        its check while the recomputation still runs — so no check here is one
        that cannot fail. Prints `N assertions, M bad`; non-zero when M != 0.

Usage:
  python3 outcome-checks.py --receipt <accepted-response.json> --history <rows.json> \\
      --refs <refs.json> [--out <recomputed.json>] [--expect <accepted-outcome.json>]
  python3 outcome-checks.py --selftest
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent / "live-proof-final"

# The 14 names, in the run-sheet's order. The committed accepted vector uses them
# verbatim; nothing here may rename, add or drop one.
NAMES = (
    "one_new_history_row",
    "new_row_is_receipt",
    "receipt_ok_and_six_commands",
    "receipt_set_element_refs_in_order",
    "receipt_set_element_targets",
    "refs_admitted_live",
    "live_clip_refs",
    "live_gold_params",
    "live_cyan_params",
    "same_clip_ids_and_timing",
    "control_unchanged_vs_seed",
    "one_title_NEW_TITLE_1_at_10_hold_1_5",
    "prior_rows_still_present_in_order",
    "history_head_is_receipt_revision",
)

# Which read each check is recomputed from. "receipt" is the accepted response
# (which also carries "the seed", its own pre-image read), "history" the
# post-commit history read, "refs" the admitted-live-refs read.
DERIVED_FROM = {
    "one_new_history_row": "history+receipt",
    "new_row_is_receipt": "history+receipt",
    "receipt_ok_and_six_commands": "receipt",
    "receipt_set_element_refs_in_order": "receipt",
    "receipt_set_element_targets": "receipt",
    "refs_admitted_live": "refs",
    "live_clip_refs": "receipt+refs",
    "live_gold_params": "receipt",
    "live_cyan_params": "receipt",
    "same_clip_ids_and_timing": "receipt",
    "control_unchanged_vs_seed": "receipt",
    "one_title_NEW_TITLE_1_at_10_hold_1_5": "receipt",
    "prior_rows_still_present_in_order": "history+receipt",
    "history_head_is_receipt_revision": "history+receipt",
}

# The values the committed evidence fixes (run-sheet "Seed / receipt / history-row
# observables"; report-small.md). A freeze run recomputes these booleans, not
# these values.
OCCURRENCE = "occurrence:le4-small1-occ-00"
MOTION_IDS = ("effect-00", "effect-01", "effect-02")
MOTION_REFS = ("le4-gold", "le4-cyan", "le4-gold")
GOLD_REV = "sha256:d8eaaf4855528d7c36e434a3c7ef07a73229f6aee70599e03d8fc1b41cf74fb8"
CYAN_REV = "sha256:dcb5e113e7016f7c0a0792a66364be41a158b2a2a536c26b3d7b49aaaebed6ea"
PACK_ID = "project_4944f3baaa40481ba360"
GOLD_PARAMS = {"color": "#FFD34E", "size": 120, "text": "REHEARSAL 1"}
GOLD2_PARAMS = {"color": "#FFD34E", "size": 120, "text": "REHEARSAL 3"}
CYAN_PARAMS = {"background": "#42D9FF", "label": "REHEARSAL 2", "placeholder": True}
CONTROL_ID = "shot-title-00"
TITLE = {
    "at": 10,
    "clipType": "text-card",
    "hold": 1.5,
    "id": "new-title-1",
    "params": {"content": "NEW TITLE 1"},
    "track": "picture",
}


# --- readers of the three reads -------------------------------------------------
# Every one of these raises on a malformed read; `compute()` catches that and
# records the check as false, so a mutation never stops the recomputation.


def result(receipt: dict) -> dict:
    """The accepted response's own result block (what the run reports it did)."""
    return receipt["receipt"]["result"]


def accepted_publication_id(receipt: dict) -> str:
    """The accepted publication id, from the names the response gives it.

    `receipt.result` carries no `accepted_publication_id`: the response names the
    accepted publication as the receipt's own id (`receipt.receipt_id`) and mirrors
    it in its data block (`data.accepted_publication_id`). Both must agree.
    """
    rid = receipt["receipt"]["receipt_id"]
    mirror = receipt.get("data", {}).get("accepted_publication_id")
    if mirror is not None and mirror != rid:
        raise ValueError(f"the response mirrors accepted_publication_id {mirror!r} but its receipt id is {rid!r}")
    return rid


def commands(receipt: dict) -> list:
    return result(receipt)["commands"]


def steps(receipt: dict) -> list:
    return result(receipt)["steps"]


def by_op(receipt: dict, op: str) -> list:
    return [c for c in commands(receipt) if c.get("op") == op]


def post_clips(receipt: dict) -> list:
    """The run's post-state clip list: what the accepted response says landed."""
    return result(receipt)["canonical_document"]["internal_timeline_revisions"][0]["payload"]["clips"]


def clip(clips: list, clip_id: str) -> dict:
    for c in clips:
        if c.get("id") == clip_id:
            return c
    raise KeyError(f"no clip {clip_id!r} in the read")


def seed_clips(receipt: dict) -> list:
    """The run's own pre-image read of `clips`, from its last `doc.patch` expect.

    The run committed no separate seed read; this is the only read of its own
    four pre-existing clips in the accepted response.  The read is that command's
    pre-image (four clips, no `new-title-1`), which is why the post-state has one
    row/clip more than it.
    """
    for cmd in reversed(commands(receipt)):
        if cmd.get("op") != "doc.patch":
            continue
        for key, exp in (cmd.get("expect") or {}).items():
            if key.endswith("/source::clips") and exp.get("state") == "present":
                return exp["value"]
    raise KeyError("the response carries no /source::clips pre-image read")


def parent_rows(history: list, publication_id: str) -> list:
    """Indexes of the history rows whose `publication_id` is the parent's."""
    return [i for i, r in enumerate(history) if r.get("publication_id") == publication_id]


def patch_targets(cmd: dict) -> list:
    """The clip refs a `doc.patch` changes, in change order, deduplicated."""
    out: list[str] = []
    for change in cmd.get("args", {}).get("changes", []):
        path = change.get("path") or []
        if len(path) >= 2 and path[0] == "clips" and isinstance(path[1], str) and path[1].startswith("id:"):
            ref = f"{OCCURRENCE}/clip:{path[1][3:]}"
            if ref not in out:
                out.append(ref)
    return out


def patch_expect_refs(cmd: dict) -> list:
    """The clip refs a `doc.patch` declares expectations on, in read order."""
    out: list[str] = []
    for key in cmd.get("expect") or {}:
        ref = key.split("::", 1)[0]
        if "/clip:" in ref and ref not in out:
            out.append(ref)
    return out


def canonical(value) -> str:
    """Key-order-insensitive comparison form for a deep-equal check."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


# --- the 14 checks --------------------------------------------------------------


def one_new_history_row(reads: dict) -> bool:
    """Exactly one history row after the run's parent, which the read names once."""
    parent = result(reads["receipt"])["previous_publication_id"]
    history = reads["history"]
    ix = parent_rows(history, parent)
    return len(ix) == 1 and len(history) - ix[0] - 1 == 1


def new_row_is_receipt(reads: dict) -> bool:
    """The added row *is* this receipt: its publication id is the accepted one."""
    history = reads["history"]
    return bool(history) and history[-1].get("publication_id") == accepted_publication_id(reads["receipt"])


def receipt_ok_and_six_commands(reads: dict) -> bool:
    """The response is an accepted 6-command / 6-step commit: 3 element + 3 patch."""
    receipt = reads["receipt"]
    cmds, stps = commands(receipt), steps(receipt)
    return (
        receipt.get("ok") is True
        and receipt.get("status") == "accepted"
        and len(cmds) == 6
        and len(stps) == 6
        and len(by_op(receipt, "clip.set-element")) == 3
        and len(by_op(receipt, "doc.patch")) == 3
    )


def receipt_set_element_refs_in_order(reads: dict) -> bool:
    """The three element placements carry gold, cyan, gold, in that order."""
    got = tuple(c.get("args", {}).get("elementRef", {}).get("id") for c in by_op(reads["receipt"], "clip.set-element"))
    return got == MOTION_REFS


def receipt_set_element_targets(reads: dict) -> bool:
    """The placements and the three patches target effect-00/01/02, in order."""
    receipt = reads["receipt"]
    targets = [f"{OCCURRENCE}/clip:{cid}" for cid in MOTION_IDS]
    placed = by_op(receipt, "clip.set-element")
    if [c.get("select") for c in placed] != targets:
        return False
    if [c.get("resolved") for c in placed] != [[t] for t in targets]:
        return False
    patches = by_op(receipt, "doc.patch")
    if [patch_targets(c) for c in patches] != [[t] for t in targets]:
        return False
    # The patches' own declared expectations must name the same clips they change.
    return [patch_expect_refs(c) for c in patches] == [[t] for t in targets]


def refs_admitted_live(reads: dict) -> bool:
    """The refs read is the admitted-live read: these two ids, effect, pinned."""
    refs = reads["refs"]
    expected = {
        "le4-gold": {"id": "le4-gold", "kind": "effect", "packId": PACK_ID, "revision": GOLD_REV},
        "le4-cyan": {"id": "le4-cyan", "kind": "effect", "packId": PACK_ID, "revision": CYAN_REV},
    }
    for ref_id, fields in expected.items():
        entry = refs.get(ref_id)
        if not isinstance(entry, dict) or any(entry.get(k) != v for k, v in fields.items()):
            return False
    return True


def live_clip_refs(reads: dict) -> bool:
    """The live motion clips carry the admitted refs: gold, cyan, gold."""
    clips, refs = post_clips(reads["receipt"]), reads["refs"]
    motion = [clip(clips, cid) for cid in MOTION_IDS]
    if [c.get("clipType") for c in motion] != list(MOTION_REFS):
        return False
    for c, ref_id in zip(motion, MOTION_REFS):
        ref = c.get("elementRef")
        if not isinstance(ref, dict) or ref.get("id") != ref_id or c.get("clipType") != ref.get("id"):
            return False
        admitted = refs.get(ref_id)
        if not isinstance(admitted, dict) or ref != admitted:
            return False
    return True


def live_gold_params(reads: dict) -> bool:
    """Both gold clips carry exactly gold's parameters."""
    clips = post_clips(reads["receipt"])
    return clip(clips, "effect-00").get("params") == GOLD_PARAMS and clip(clips, "effect-02").get("params") == GOLD2_PARAMS


def live_cyan_params(reads: dict) -> bool:
    """The cyan clip carries exactly cyan's parameters."""
    return clip(post_clips(reads["receipt"]), "effect-01").get("params") == CYAN_PARAMS


def same_clip_ids_and_timing(reads: dict) -> bool:
    """The pre-existing clips keep their ids and timing against the run's own read."""
    seed, clips = seed_clips(reads["receipt"]), post_clips(reads["receipt"])
    for s in seed:
        landed = clip(clips, s["id"])
        if landed.get("at") != s.get("at") or landed.get("hold") != s.get("hold"):
            return False
    return len(seed) == 4


def control_unchanged_vs_seed(reads: dict) -> bool:
    """The untouched control clip is unchanged against the run's own read."""
    seed = clip(seed_clips(reads["receipt"]), CONTROL_ID)
    return canonical(clip(post_clips(reads["receipt"]), CONTROL_ID)) == canonical(seed)


def one_title_NEW_TITLE_1_at_10_hold_1_5(reads: dict) -> bool:
    """Exactly one `list.insert` adds this title, and the document carries one."""
    inserts = [
        change
        for cmd in by_op(reads["receipt"], "doc.patch")
        for change in cmd.get("args", {}).get("changes", [])
        if change.get("op") == "list.insert" and change.get("path") == ["clips"]
    ]
    if len(inserts) != 1 or canonical(inserts[0].get("value")) != canonical(TITLE):
        return False
    return sum(1 for c in post_clips(reads["receipt"]) if canonical(c) == canonical(TITLE)) == 1


def prior_rows_still_present_in_order(reads: dict) -> bool:
    """The parent row sits immediately before the added row; earlier rows are intact."""
    receipt, history = reads["receipt"], reads["history"]
    if len(history) < 2:
        return False
    parent, last = history[-2], history[-1]
    if (
        parent.get("publication_id") != result(receipt)["previous_publication_id"]
        or parent.get("revision_id") != result(receipt)["previous_revision_id"]
    ):
        return False
    earlier = history[:-2]
    seen = {(r.get("revision_id"), r.get("publication_id")) for r in earlier}
    if len(seen) != len(earlier):
        return False
    reserved = {
        (parent.get("revision_id"), parent.get("publication_id")),
        (last.get("revision_id"), last.get("publication_id")),
    }
    return not (seen & reserved)


def history_head_is_receipt_revision(reads: dict) -> bool:
    """The history head is the revision this receipt accepted."""
    history = reads["history"]
    return bool(history) and history[-1].get("revision_id") == result(reads["receipt"])["accepted_revision_id"]


CHECKS = {
    "one_new_history_row": one_new_history_row,
    "new_row_is_receipt": new_row_is_receipt,
    "receipt_ok_and_six_commands": receipt_ok_and_six_commands,
    "receipt_set_element_refs_in_order": receipt_set_element_refs_in_order,
    "receipt_set_element_targets": receipt_set_element_targets,
    "refs_admitted_live": refs_admitted_live,
    "live_clip_refs": live_clip_refs,
    "live_gold_params": live_gold_params,
    "live_cyan_params": live_cyan_params,
    "same_clip_ids_and_timing": same_clip_ids_and_timing,
    "control_unchanged_vs_seed": control_unchanged_vs_seed,
    "one_title_NEW_TITLE_1_at_10_hold_1_5": one_title_NEW_TITLE_1_at_10_hold_1_5,
    "prior_rows_still_present_in_order": prior_rows_still_present_in_order,
    "history_head_is_receipt_revision": history_head_is_receipt_revision,
}


# --- the recomputed document ----------------------------------------------------


def compute(receipt: dict, history: list, refs: dict) -> dict:
    """Recompute the 14 booleans and the run-sheet's derived values from the reads.

    A read that does not carry what a check needs makes that check false; it never
    raises out of here, so a witness always gets a gateable result.
    """
    reads = {"receipt": receipt, "history": history, "refs": refs}
    checks = {}
    for name in NAMES:
        try:
            checks[name] = bool(CHECKS[name](reads))
        except Exception:
            checks[name] = False

    def safe(fn, default):
        try:
            return fn()
        except Exception:
            return default

    rows = history if isinstance(history, list) else []
    head = rows[-1] if rows else {}
    return {
        "checks": checks,
        "derived_from": {name: DERIVED_FROM[name] for name in NAMES},
        "history_rows": len(rows),
        "new_rows": safe(lambda: [r.get("publication_id") for r in rows[parent_rows(rows, result(receipt)["previous_publication_id"])[0] + 1:]], []),
        "head": {"revision_id": head.get("revision_id"), "publication_id": head.get("publication_id")},
        "motion_clips": safe(
            lambda: [{"id": c["id"], "elementRef": c.get("elementRef"), "params": c.get("params")}
                     for c in (clip(post_clips(receipt), cid) for cid in MOTION_IDS)],
            [],
        ),
        "control": safe(lambda: clip(post_clips(receipt), CONTROL_ID), None),
        "title": safe(lambda: [c for c in post_clips(receipt) if canonical(c) == canonical(TITLE)], []),
    }


def load(path: str) -> object:
    return json.loads(Path(path).read_text())


def report_document(doc: dict, out: str | None, quiet: bool = False) -> None:
    text = json.dumps(doc, indent=1) + "\n"
    if not quiet:
        sys.stdout.write(text)
    if out:
        Path(out).write_text(text)


def report_false(doc: dict) -> int:
    """Name every false check on stderr (stdout stays the document, so it pipes)."""
    false = [name for name in NAMES if not doc["checks"].get(name)]
    for name in false:
        print(f"FAIL: {name} is false", file=sys.stderr)
    if not false:
        print(f"outcome-checks: OK — {len(NAMES)} of {len(NAMES)} checks true "
              f"({doc['history_rows']} history rows, head {doc['head']['publication_id']})",
              file=sys.stderr)
    return 3 if false else 0


def compare(doc: dict, expect_path: str) -> int:
    """Compare the recomputed checks to the accepted vector; name every difference."""
    expected = load(expect_path)
    want = expected.get("checks", {}) if isinstance(expected, dict) else {}
    advised: list[str] = []
    for name in NAMES:
        if name not in want:
            advised.append(f"FAIL: {name}: absent from {expect_path}")
        elif bool(want[name]) != bool(doc["checks"][name]):
            advised.append(f"FAIL: {name}: recomputed {bool(doc['checks'][name])}, "
                           f"{expect_path} says {bool(want[name])}")
    for name in sorted(set(want) - set(NAMES)):
        advised.append(f"FAIL: {name}: {expect_path} names a check this runner does not recompute")
    for line in advised:
        print(line, file=sys.stderr)
    if not advised:
        print(f"outcome-checks: the recomputed checks match {expect_path} exactly "
              f"({len(NAMES)} of {len(NAMES)})", file=sys.stderr)
    return 4 if advised else 0


# --- offline self-test ----------------------------------------------------------


def mutations() -> list[tuple[str, str, object]]:
    """(check it must flip, what was perturbed, mutator over a copy of the reads).

    One mutation per check, in the run-sheet's order, plus a per-clause extra where
    a check has more than one independent clause. The mutator edits one read in
    place; nothing else about the reads changes.
    """

    def command(reads: dict, i: int) -> dict:
        return reads["receipt"]["receipt"]["result"]["commands"][i]

    def landed(reads: dict, i: int) -> dict:
        return reads["receipt"]["receipt"]["result"]["canonical_document"]["internal_timeline_revisions"][0]["payload"]["clips"][i]

    return [
        ("one_new_history_row",
         "history lists the parent row twice (the added row carries the parent's publication id)",
         lambda r: r["history"].insert(-1, dict(r["history"][-2]))),
        ("new_row_is_receipt",
         "the last history row's publication_id is not the accepted one",
         lambda r: r["history"][-1].__setitem__("publication_id", "txn-00000000000000000000000000000000")),
        ("receipt_ok_and_six_commands",
         "the response's status is 'rejected'",
         lambda r: r["receipt"].__setitem__("status", "rejected")),
        ("receipt_ok_and_six_commands",
         "the response carries five steps, not six",
         lambda r: r["receipt"]["receipt"]["result"]["steps"].pop()),
        ("receipt_set_element_refs_in_order",
         "the first placement asks for le4-cyan",
         lambda r: command(r, 0)["args"]["elementRef"].__setitem__("id", "le4-cyan")),
        ("receipt_set_element_targets",
         "the first placement's select is effect-01, not effect-00",
         lambda r: (command(r, 0).__setitem__("select", f"{OCCURRENCE}/clip:effect-01"),
                    command(r, 0).__setitem__("resolved", [f"{OCCURRENCE}/clip:effect-01"]))),
        ("receipt_set_element_targets",
         "the first patch changes effect-02's params, not effect-00's",
         lambda r: command(r, 1)["args"]["changes"][0]["path"].__setitem__(1, "id:effect-02")),
        ("refs_admitted_live",
         "the refs read admits le4-gold as kind 'footage' (this record is read by two checks)",
         lambda r: r["refs"]["le4-gold"].__setitem__("kind", "footage")),
        ("live_clip_refs",
         "the live effect-01 clip's clipType no longer equals its elementRef id",
         lambda r: landed(r, 1).__setitem__("clipType", "am-footage")),
        ("live_clip_refs",
         "the live effect-00 clip's elementRef carries an unpinned revision",
         lambda r: landed(r, 0)["elementRef"].__setitem__("revision", "sha256:" + "0" * 64)),
        ("live_gold_params",
         "the live effect-00 clip's text size is 130, not 120",
         lambda r: landed(r, 0)["params"].__setitem__("size", 130)),
        ("live_gold_params",
         "the live effect-02 clip says REHEARSAL 4",
         lambda r: landed(r, 2)["params"].__setitem__("text", "REHEARSAL 4")),
        ("live_cyan_params",
         "the live effect-01 clip no longer shows the placeholder card",
         lambda r: landed(r, 1)["params"].__setitem__("placeholder", False)),
        ("same_clip_ids_and_timing",
         "the live effect-01 clip's hold moved off the seed's 1.5",
         lambda r: landed(r, 1).__setitem__("hold", 2.0)),
        ("control_unchanged_vs_seed",
         "the untouched control clip's text moved off its seed value",
         lambda r: landed(r, 3)["params"].__setitem__("content", "SMALL CONTROL TITLE 2")),
        ("one_title_NEW_TITLE_1_at_10_hold_1_5",
         "the single list.insert adds its title at 12 s, not 10",
         lambda r: command(r, 5)["args"]["changes"][0]["value"].__setitem__("at", 12)),
        ("one_title_NEW_TITLE_1_at_10_hold_1_5",
         "the response carries no list.insert on clips at all",
         lambda r: command(r, 5)["args"].__setitem__(
             "changes", [c for c in command(r, 5)["args"]["changes"] if c.get("op") != "list.insert"])),
        ("prior_rows_still_present_in_order",
         "the parent row's revision_id is not the one the receipt names",
         lambda r: r["history"][-2].__setitem__("revision_id", "authoring-parent-revision-" + "0" * 64)),
        ("prior_rows_still_present_in_order",
         "an earlier row was rewritten: the bootstrap row appears twice",
         lambda r: r["history"].insert(0, dict(r["history"][0]))),
        ("history_head_is_receipt_revision",
         "the history head is not the revision this receipt accepted",
         lambda r: r["history"][-1].__setitem__("revision_id", "authoring-parent-revision-" + "f" * 64)),
    ]


def selftest() -> int:
    """Offline: the accepted vector reproduces, and every check here can fail."""
    passed = failed = 0

    def report(good: bool, what: str) -> None:
        nonlocal passed, failed
        if good:
            passed += 1
            print(f"ok    {what}")
        else:
            failed += 1
            print(f"bad   {what}")

    receipt = load(str(EVIDENCE / "commit-small1-receipt.json"))
    history = load(str(EVIDENCE / "rows-after-commit.json"))
    refs = load(str(EVIDENCE / "refs-small1.json"))
    accepted = load(str(EVIDENCE / "outcome-small1.json"))
    base = {"receipt": receipt, "history": history, "refs": refs}
    doc = compute(receipt, history, refs)

    # (a) the 14 names, exactly, all true on the accepted vector.
    report(tuple(doc["checks"]) == NAMES, f"all {len(NAMES)} run-sheet names present, exactly, in order")
    report(all(doc["checks"].values()),
           f"the accepted vector recomputes to {sum(doc['checks'].values())} of {len(NAMES)} true")
    report(doc["checks"] == accepted["checks"],
           "the recomputed checks equal the committed outcome-small1.json's checks object")

    # (b) the whole document, on every key the committed outcome carries (checks
    # already compared for equality above; the rest by value).
    diffs = [k for k, v in accepted.items() if doc.get(k) != v]
    report(not diffs,
           f"the recomputed document equals the committed outcome on every key it carries "
           f"({', '.join(sorted(accepted))})" + (f" — differs on {diffs}" if diffs else ""))
    report(sorted(set(doc) - set(accepted)) == ["derived_from"],
           "the recomputed document adds only the derived_from map")

    # (c) one mutation per check (and per-clause extras): each flips its check and
    # the recomputation still runs.
    flipped_by: dict[str, set] = {}
    for name, what, mutate in mutations():
        reads = copy.deepcopy(base)
        try:
            mutate(reads)
        except Exception as exc:
            report(False, f"mutation[{name}] could not be applied: {type(exc).__name__}: {exc}")
            continue
        try:
            mutant = compute(reads["receipt"], reads["history"], reads["refs"])
        except Exception as exc:
            report(False, f"mutation[{name}]: the recomputation raised {type(exc).__name__}: {exc}")
            continue
        flipped = {k for k, v in mutant["checks"].items() if not v}
        flipped_by.setdefault(name, set()).update(flipped)
        report(name in flipped, f"mutation[{name}]: {what} → {name} false "
                               f"(flipped: {', '.join(sorted(flipped)) or 'none'})")

    # (d) no check is a constant: every name is reachable from its own mutation.
    unreachable = [n for n in NAMES if n not in flipped_by or n not in flipped_by[n]]
    report(not unreachable,
           f"every one of the {len(NAMES)} checks is reachable from its own mutation"
           + (f" — unreachable: {unreachable}" if unreachable else ""))
    targets = [m[0] for m in mutations()]
    report(all(targets.count(name) >= 1 for name in NAMES),
           f"{len(targets)} mutations, one or more per check")

    print(f"outcome-checks selftest: {passed} assertions, {failed} bad")
    if failed:
        print("outcome-checks selftest: FAILED")
        return 1
    print("outcome-checks selftest: OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--receipt", help="the run's accepted commit response (JSON)")
    ap.add_argument("--history", help="the run's post-commit history read (JSON)")
    ap.add_argument("--refs", help="the run's admitted-live-refs read (JSON)")
    ap.add_argument("--out", help="also write the recomputed document here")
    ap.add_argument("--expect", help="also compare the recomputed checks to this vector")
    ap.add_argument("--selftest", action="store_true", help="offline: prove every check can fail")
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()
    if not (args.receipt and args.history and args.refs):
        ap.error("--receipt, --history and --refs are all required (or use --selftest)")

    doc = compute(load(args.receipt), load(args.history), load(args.refs))
    report_document(doc, args.out)
    rc = report_false(doc)
    if args.expect:
        rc = rc or compare(doc, args.expect)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
