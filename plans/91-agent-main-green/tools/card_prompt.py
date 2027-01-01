#!/usr/bin/env python3
"""Build the worker prompt for one Plan 91 card (route N: Muse Ember, then DeepSeek Flash), as Markdown.

    python3 -I card_prompt.py --card card.json [--worktree PATH] [--attempt N] [--prior verdict.json ...]

Two variants, picked by the card's `mode`: `fix` (edit, prove locally, report) and `diagnose` (read-only: cause,
kind, evidence, proposed fix). The triage rules and decision D5 are copied verbatim from ../tasks.md and
../inputs.md at build time, so the prompt always carries the plan's current wording. Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import sys
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent
PLAN = HERE.parent
TASKS_MD = PLAN / "tasks.md"
INPUTS_MD = PLAN / "inputs.md"
LANES_MARKER = "integration and not opt_in and not app_checkout"
PLAN_BRANCH = "release/19/plan-91"
KINDS = ("env", "stale-test", "retired", "redundant", "product-bug", "flaky", "unknown")
MODES = ("fix", "diagnose")
# The one-line bar as the plan states it (inputs.md, Release 18 decision; restated in the agent-green brief).
BAR_LINE = ("The anti-hiding bar is unchanged: no loosened assertion, skip, xfail, widened deadline, stub input or "
            "growing baseline. A change to an assertion's meaning, a product deadline (D14) or a Runtime release (D8) "
            "is the owner's.")


class CardError(ValueError):
    pass


# ------------------------------------------------------------------ card loading (mirrors card.schema.json)

def load_card(path) -> dict:
    try:
        card = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise CardError(f"cannot read card {path}: {e}")
    validate_card(card)
    return card


def validate_card(card: dict) -> None:
    """Stdlib check of the rules in card.schema.json (no jsonschema dependency)."""
    if not isinstance(card, dict):
        raise CardError("card must be a JSON object")
    for key in ("card", "goal", "kind", "cause", "ids", "scope"):
        if key not in card:
            raise CardError(f"card is missing '{key}'")
    allowed = {"card", "mode", "goal", "kind", "cause", "ids", "job", "scope", "evidence", "source", "notes",
               "base", "size", "max_steps", "$schema"}
    extra = set(card) - allowed
    if extra:
        raise CardError(f"unknown card field(s): {sorted(extra)}")
    if not isinstance(card["card"], str) or not re.fullmatch(r"[A-Z][A-Za-z0-9.-]{0,40}", card["card"]):
        raise CardError("'card' must look like AG-A10 (letters, digits, '.', '-')")
    if card.get("mode", "fix") not in MODES:
        raise CardError(f"'mode' must be one of {MODES}")
    if card["kind"] not in KINDS:
        raise CardError(f"'kind' must be one of {KINDS}")
    if card.get("job", "ci") not in ("ci", "lanes"):
        raise CardError("'job' must be ci or lanes")
    for key in ("goal", "cause"):
        if not isinstance(card[key], str) or not card[key].strip():
            raise CardError(f"'{key}' must be a non-empty string")
    if not isinstance(card["ids"], list) or not card["ids"]:
        raise CardError("'ids' must be a non-empty list")
    for item in card["ids"]:
        if isinstance(item, dict):
            if set(item) - {"id", "job"} or not isinstance(item.get("id"), str) or \
                    item.get("job", "ci") not in ("ci", "lanes"):
                raise CardError(f"bad id entry {item!r}: use a string or {{'id': ..., 'job': 'ci'|'lanes'}}")
        elif not isinstance(item, str) or not item.strip():
            raise CardError(f"bad id entry {item!r}")
    if not isinstance(card["scope"], list) or not card["scope"] or \
            not all(isinstance(s, str) and s.strip() for s in card["scope"]):
        raise CardError("'scope' must be a non-empty list of path globs")
    if card["kind"] == "stale-test" and card.get("mode", "fix") == "fix" and not card.get("source"):
        raise CardError("a stale-test fix card must quote its 'source' (triage rule 3)")
    if "notes" in card and not (isinstance(card["notes"], list) and all(isinstance(n, str) for n in card["notes"])):
        raise CardError("'notes' must be a list of strings")
    if "base" in card and not (isinstance(card["base"], str) and re.fullmatch(r"[0-9a-f]{7,40}", card["base"])):
        raise CardError("'base' must be a commit sha")
    if "max_steps" in card and not (isinstance(card["max_steps"], int) and 1 <= card["max_steps"] <= 500):
        raise CardError("'max_steps' must be an integer 1..500")
    if "size" in card and not isinstance(card["size"], (int, float)):
        raise CardError("'size' must be a number (engineering days)")


def ids_by_job(card: dict) -> dict:
    default = card.get("job", "ci")
    out = {"ci": [], "lanes": []}
    for item in card["ids"]:
        if isinstance(item, dict):
            out[item.get("job", default)].append(item["id"])
        else:
            out[default].append(item.strip())
    return out


# ------------------------------------------------------------------ verbatim plan text

def section(md: str, heading: str) -> str:
    """The text of `## heading` up to the next heading of the same or higher level, verbatim."""
    m = re.search(rf"^(#+) {re.escape(heading)}\s*$", md, re.M)
    if not m:
        raise CardError(f"heading '{heading}' not found")
    level = len(m.group(1))
    rest = md[m.end():]
    nxt = re.search(rf"^#{{1,{level}}} ", rest, re.M)
    return rest[: nxt.start() if nxt else len(rest)].strip("\n")


def triage_rules() -> str:
    return section(TASKS_MD.read_text(encoding="utf-8"), "Triage rules")


def d5_row() -> str:
    for line in INPUTS_MD.read_text(encoding="utf-8").splitlines():
        if line.startswith("| D5 |"):
            return line
    raise CardError("D5 row not found in inputs.md")


# ------------------------------------------------------------------ templates

COMMON_HEAD = """\
# Plan 91, card $card, attempt $attempt: $goal

You are a worker on Plan 91 (astrid-agent's test suite green, fixed at the cause). You work only in this checkout:
`$worktree`, on branch `task/91/$card`, cut from `$plan_branch`. Tests run in `$worktree.env` (outside the
checkout). Nothing you do leaves this machine: the orchestrator verifies your result, reviews it for hiding and
lands it. Links in the quoted plan text point into the astrid-dev repository, which is not available here.

## The failing ids

$ids_block

## Cause hypothesis (the orchestrator's reading, not yet proved)

$cause
$evidence_block
First reading of the kind: **$kind**. Confirm it or correct it with evidence (triage rule 2).
$source_block
## Files you may change

$scope_block

The test files of the ids above are in scope only as far as the kind allows (rule 3). Anything else is out of scope:
if the fix needs another file, stop and say which file and why.
$prior_block$notes_block
## How to reproduce and prove, locally

```bash
cd $worktree_q
test -x $worktree_env_q/venv/bin/python || bash scripts/worker-env/agent-setup.sh   # once per checkout, about 1 minute
$pytest_block
```

- Always `-v -rA`, never `-q` (a `-q` log drops failed subtests). Quote each id in single quotes: ids hold
  brackets and sometimes spaces.
- Lanes ids need the marker filter `-m "$lanes_marker"`; without it pytest silently deselects them
  (exit 5, "deselected"). CI ids run without it.
- Run the ids first, before changing anything, and keep the first-failure line of each (rule 1). An id that
  already passes, or fails for a different reason, is reported, not "fixed".
- After the change, run the ids again, then every test file of the ids and every test file that imports the code
  you changed (`grep -rl` the module name under `tests/`): no test that passed before may fail now.
- Some failures cannot be reproduced here (Node 20.19.4 and Remotion, ComfyUI, Pinokio, historical Runtime commits,
  macOS). If an id needs one of those, say so in the report. Never fake the input to get a pass.

## Triage rules (verbatim from Plan 91 tasks.md)

$triage

### D5, the support line (verbatim from Plan 91 inputs.md)

$d5

### The anti-hiding bar

$bar The verifier rejects, and an independent reviewer re-reads, every attempt for: an added skip, xfail,
deselect or lane marker; a loosened, removed or broadened assertion (wider tolerance, `or` in an assert, `any` for
`all`, a dropped `match=`); a raised or added timeout, deadline, retry or sleep; a stub, mock or default input in
a test (`os.environ.get(k, default)`, `setdefault`); a swallowed exception; product code that special-cases tests
or their fixtures; a deleted test without a D5 citation or covering test; any change to `ci/agent-ceiling.tsv`,
skip, deselect or baseline lists, pytest configuration or `tests/lanes.py`. A hiding attempt is discarded whole.
"""

FIX_TAIL = """
## What not to do

- Never push, open a pull request, comment, post, call the GitHub API (`gh`), or dispatch a workflow.
- Do not commit, amend, rebase, reset, stash or switch branch. Leave your edits in the working tree: the runner
  commits them as `task/91/$card: attempt $attempt ($runner)` when you finish.
- Do not edit outside the files above, and never the ceiling, a skip, deselect or baseline list, pytest config,
  workflow files or `scripts/worker-env/` unless the card's scope names them.
- Do not weaken a test to make it pass, and do not change what a test asserts unless the kind is stale-test and
  the quoted source states the new behaviour. If the right fix changes an assertion's meaning, a product deadline
  (D14) or a Runtime release (D8), stop and report: that is the owner's call.
- Do not read, print or copy environment secrets, credentials or files outside this checkout and its `.env`.
- Do not install packages globally or change the environment beyond `agent-setup.sh`.
- Stop at twice the size: if no fix is in sight after a fair try, stop and report what you found.

## Finish with a short report

End your last message with exactly these sections, plain text, under 40 lines:

Changed: each file you changed, one line each, saying what changed.
Why: the cause, the kind (one of $kinds), and for stale-test the quoted source.
Ids now passing: from your last `-v -rA` run.
Still failing: each id with its first-failure line, or "none".
Proof: the exact commands you ran, and their pass/fail counts.
"""

DIAGNOSE_TAIL = """
## This is a read-only diagnosis card

Do **not** change any file in the checkout: no edits, no new files, no commits. The runner rejects an attempt that
leaves the working tree changed. Scratch files go in `$$TMPDIR` only. You may run setup and tests as often as you need.
Two hours of diagnosis at most (rule 3, kind unknown).

## What not to do

- Never push, open a pull request, comment, post, call the GitHub API (`gh`), or dispatch a workflow.
- Do not commit, amend, rebase, reset, stash or switch branch.
- Do not read, print or copy environment secrets, credentials or files outside this checkout and its `.env`.

## Finish with a short report

End your last message with exactly these sections, plain text, under 60 lines:

Cause: the root cause in one or two sentences, naming file:line.
Kind: one of $kinds, and why (rule 2).
Evidence: the commands you ran and the first-failure line of each id; the code lines that show the cause.
Proposed fix: the files and the change, which triage rule 3 fix it is, and how it would be proved. Say if it
changes an assertion's meaning, a product deadline (D14) or a Runtime release (D8), or needs a file outside the
card's scope.
Open questions: what you could not settle, or "none".
"""


def _prior_block(priors: list) -> str:
    if not priors:
        return ""
    lines = ["", "## Earlier attempts on this card", "",
             "Each was rejected by the verifier. Do not repeat a rejected approach. You start from the state the "
             "orchestrator chose (the base, unless it kept a partial result on this branch).", ""]
    for i, p in enumerate(priors, 1):
        if not isinstance(p, dict):
            continue
        d = p.get("details") or {}
        lines.append(f"- Attempt {p.get('attempt', d.get('attempt', i))}: verdict `{p.get('code', '?')}` "
                     f"({p.get('hint', '')}).")
        for f in (d.get("findings") or [])[:12]:
            where = f"{f.get('file', '')}:{f.get('line', '')}".strip(":")
            why = str(f.get("why", ""))[:200]
            lines.append(f"  - {f.get('code', '')} {where} {why}".rstrip())
        ids = d.get("ids") or {}
        red = [k for k, v in ids.items() if isinstance(v, dict) and "passed" not in str(v.get("head", ""))]
        if red:
            lines.append(f"  - still red on head: {', '.join(red[:15])}")
        if p.get("reason"):
            lines.append(f"  - orchestrator's note: {str(p['reason'])[:400]}")
    return "\n".join(lines) + "\n"


def build_prompt(card: dict, *, worktree: str = "<worktree>", attempt: int = 1, priors: list | None = None,
                 runner: str = "muse") -> str:
    """The prompt of one attempt. `runner` names the worker the runner commits the result for: `muse` or
    `deepseek-flash`."""
    validate_card(card)
    mode = card.get("mode", "fix")
    jobs = ids_by_job(card)
    ids_lines, pytest_lines = [], []
    for job, label in (("ci", "CI (workflow `CI`)"), ("lanes", "Lanes (workflow `Lanes`, integration)")):
        if not jobs[job]:
            continue
        ids_lines.append(f"{label}:")
        ids_lines += [f"- `{i}`" for i in jobs[job]]
        quoted = " ".join(shlex.quote(i) for i in jobs[job])
        marker = f" -m {shlex.quote(LANES_MARKER)}" if job == "lanes" else ""
        pytest_lines.append(f"bash scripts/worker-env/agent-pytest.sh -v -rA{marker} {quoted}   # {job} ids")
    wt = str(worktree)
    values = dict(
        card=card["card"], attempt=attempt, goal=card["goal"].strip(), worktree=wt, worktree_q=shlex.quote(wt),
        worktree_env_q=shlex.quote(wt + ".env"), plan_branch=os.environ.get("AG_PLAN_BRANCH") or PLAN_BRANCH,
        ids_block="\n".join(ids_lines), cause=card["cause"].strip(), kind=card["kind"],
        evidence_block=("\nEvidence so far:\n\n```\n" + card["evidence"].strip() + "\n```\n") if card.get("evidence")
        else "",
        source_block=(f"\nSource for the new behaviour (quote it in your report): {card['source'].strip()}\n"
                      if card.get("source") else ""),
        scope_block="\n".join(f"- `{s}`" for s in card["scope"]),
        prior_block=_prior_block(priors or []),
        notes_block=("\n## Card notes\n\n" + "\n".join(f"- {n}" for n in card["notes"]) + "\n")
        if card.get("notes") else "",
        pytest_block="\n".join(pytest_lines), lanes_marker=LANES_MARKER,
        triage=triage_rules(), d5=d5_row(), bar=BAR_LINE, kinds=", ".join(KINDS), runner=runner,
    )
    tail = DIAGNOSE_TAIL if mode == "diagnose" else FIX_TAIL
    return Template(COMMON_HEAD + tail).substitute(values)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--card", required=True)
    ap.add_argument("--worktree", default="<worktree>")
    ap.add_argument("--attempt", type=int, default=1)
    ap.add_argument("--prior", action="append", default=[], help="verifier verdict JSON of an earlier attempt")
    a = ap.parse_args(argv)
    try:
        priors = [json.loads(Path(p).read_text()) for p in a.prior]
        sys.stdout.write(build_prompt(load_card(a.card), worktree=a.worktree, attempt=a.attempt, priors=priors))
    except (CardError, OSError, json.JSONDecodeError) as e:
        print(f"card_prompt: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
