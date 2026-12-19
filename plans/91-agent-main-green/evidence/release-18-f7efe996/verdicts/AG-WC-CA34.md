# AG-WC-CA34 — verdict: `training.checkpoint_review_sampler`

**Card:** AG-WC-CA34 (read-only verdict, route `N`), cluster `ci:C159`.
**Card asks:** is `training.checkpoint_review_sampler` *wrongly declared unavailable*, or *retired* (D5)?
**Author:** `agent-green-orchestrator` (host `i-0f5ba4fcf5c3b74ef`), 19 Dec 2026, direct-worktree path.
**Base read:** `banodoco/astrid-agent` `release/18/plan-91` (via `release/18/main` `20a90665a`).

## Verdict

**A declared-unavailable action that a user cannot reach, with a self-contradictory test pair in one file. The card's premise is met: the action is deliberately declared unavailable and is not reachable, so its *happy-path* test is not current behaviour and is a **D5 retire** (the guard/refusal test is current behaviour and is **kept**).**

## Correction to the card (id count)

The card says "16 ids". The sealed measurement says **one** id: `wave-c-cards.md:25` → `AG-C19 | 1 | tests/packs/builtin/test_training_run_ai_toolkit_support.py | ci:C159`, and `agent-ceiling.tsv:1131` has exactly one row for this file. The "16" is a transcription slip; the verdict is over the one id below.

## Evidence

**1. The declaration (deliberate, load-bearing).** `astrid/packs/training/pack.yaml`:

```yaml
generation_availability:
  actions:
    training.checkpoint_review_sampler:
      available: false
      public_action: training.training_run
      error:
        code: generation_action_unavailable
        message: Training checkpoint review sample generation is not implemented
```

Documented current state: `astrid/packs/_core/docs/references/capabilities.md:193` lists `training.checkpoint_review_sampler … unavailable | Training checkpoint review sample generation is not implemented`.

**2. The product enforces it (refusal before any work).** `require_action_available("training.checkpoint_review_sampler")` is called first in both entry points — `astrid/packs/training/actions/training_run/ai_toolkit/review.py:59` (`generate_review_samples`) and `run.py:109`. The declaration and the guard are the shipped contract.

**3. The contradiction.** The same file holds two tests that cannot both pass:

| Test | Line | Expects |
| --- | --- | --- |
| `test_checkpoint_review_sampler_is_declared_unavailable_before_remote_work` | 118 | `available is False`; `generate_review_samples(...)` raises `AstridError` code `generation_action_unavailable`; **no** remote exec/pull; no local dir |
| `test_review_downloads_mp4s_and_writes_local_html_with_configurable_text` | 185 | `generate_review_samples(...)` **succeeds** (MP4s pulled, HTML written) — a full happy path |

Because the guard runs first and unconditionally, the happy-path test is unsatisfiable. That is exactly the red on the sealed ceiling: `unit tests/packs/builtin/test_training_run_ai_toolkit_support.py::test_review_downloads_mp4s_and_writes_local_html_with_configurable_text FAILED ci:C159 → AG-C19` (`agent-ceiling.tsv:1131`; cluster `ci-clusters.md:165`, `AstridError at availability.py:189`). This reproduces the ceiling row without a local run: the guard makes success impossible by construction.

**4. No user reaches it.** The public action is `training.training_run`, and `test_training_public_action_refuses_before_loading_config_or_provisioning` proves the CLI refuses (`code: generation_action_unavailable`) before loading config or provisioning. So no reachable path exercises the sampler.

## Disposition

- **Keep** `test_checkpoint_review_sampler_is_declared_unavailable_before_remote_work` and `test_training_public_action_refuses_before_loading_config_or_provisioning` — current-behaviour guards of a deliberate refusal (the `410 retired_route` pattern the green skill names).
- **D5 retire** the happy-path test `test_review_downloads_mp4s_and_writes_local_html_with_configurable_text` — cite **the `generation_availability.training.checkpoint_review_sampler` declaration in `pack.yaml`** (with `capabilities.md:193`). Coverage of the still-supported surface (`write_review_html`, `parse_checkpoint_manifest`) is retained by `test_review_html_writer_uses_configurable_text_and_local_media_names` and `test_parse_checkpoint_manifest…`, both green.
- **Id count:** the one id (`ci:C159`) leaves the ceiling when the retire lands and the batch shows it absent with its covering tests passing.

## Caveat recorded (the `stale-test` vs `retired` boundary)

`git log -S` cannot date the declaration against the tests: `release/18/main`'s tip commit `20a90665a` ("Land Plan 32 (#801)") is a squash-merge that rewrote all three lines at once, so the "state the new behaviour and postdate the test's last change" evidence `stale-test` requires is unavailable (`tasks.md` Triage rule 2 names exactly this squash-merge trap). The kind is therefore decided by the contract, not by a date: `pack.yaml`'s explicit `generation_availability` entry **is** the product statement of current behaviour, and D5 retires what that statement no longer supports. Routing the deletion is a separate fix card; this card is read-only.

## Reused decisions

D5 (retire only behaviour outside the support line, with citation); Triage rules 0–2 (`plans/91-agent-main-green/tasks.md`); green §3B prune order.
