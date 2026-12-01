# TP-9 — Astrid Marketing fresh-agent handoff

[Tasks](../tasks.md) · [Plan](../plan.md)

**Workspace under test:** banodoco/astrid-marketing `main` at `852a8b4e20fa26fb4808ca4c42e89b5e2dfe7ec3` (merge of #5), Otto `v0.3.0` / `2c444949`.
**Date:** 1 December 2026, after the owner's stand-up session with workspaces-orchestrator.

## Run

A new general-purpose subagent had no conversation context. It was told to clone the repository into scratch, use only the files in that clone (starting at `README.md` and `agent/start.md`), use no git history, no web and no other local files, push nothing, and cite a file and line for every answer or say "not found". It answered six questions and recorded its uncertainties. The orchestrator checked each cited line against `852a8b4`.

## Answers and checks

| # | Question | Agent's answer (citation) | Check against the files |
|---|---|---|---|
| 1 | Marketing goal | Early adopters: early installs, early testers, people building on Astrid (README.md:3, strategy.md:3) | Both lines say exactly this. ✓ |
| 2 | Pieces, series, status, channels, next action | Astrid extension showcase and Into the Minkhole: both in astrid-explainers, both active, both on astrid-youtube and astrid-x, with all posts draft and unapproved (README.md:41-42; each piece's Posts table). **Next action: not found** for either. | Series, status and channels ✓. The missing next action was a real gap, fixed in astrid-marketing#6 (a `## Next action` section on each piece and in the template). |
| 3 | Series vs channel vs campaign | What / where / when and why; a channel is not a level under a series (README.md:11-15, :20) | ✓ |
| 4 | Who may post to astrid-x | Only POM, after approving the exact post (channels/astrid-x.md:13); never to a placeholder handle (agent/start.md:33), which astrid-x still is (astrid-x.md:7) | ✓ all three lines |
| 5 | Start piece `timeline-in-60-seconds` and run the checks | Copied `templates/piece`; set Series astrid-explainers and Channels to the series' defaults `astrid-youtube, astrid-x, astrid-reddit` (series/astrid-explainers/README.md:11); verified the tag against the otto.toml pin; installed Otto `v0.3.0`; ran `otto views generate`, `otto skills build`, `otto check`. **The first check failed:** the template's video-guide link broke once the template was copied into `projects/`. After fixing the link in its own copy, the check passed (exit 0). | Defaults line ✓. The template defect was real, fixed in astrid-marketing#6; a copied template now passes the check. |
| 6 | Proposed but not started | The creators-share-samples campaign (campaigns/creators-share-samples.md:3); its loop project is not created | ✓ Status `proposed` |

## Uncertainties the agent reported, and their disposition

- It added a draft post row per channel because the template's table was empty. The template now says to start with one draft row per channel (#6).
- It left Owner TBD and Status queued. The template now defaults Owner to POM (#6).
- `projects/README.md` still said the showcase had no series. Fixed in #6.
- The elapsed time, by the shell clock, was about 45 s for its shell steps. This is not a measure of the whole handoff.

## Friction filed

Stand-up and workspace friction: banodoco/otto #37–#42 and #44–#49. That covers groupings, adoption, content templates, header-line relations and views, outbound accounts, loop channels, starter gaps from four further fresh-agent runs on Otto's own `dev/`, field and table rules, the starter pin and CI, the release procedure, transition state and authority, and silent `otto check` output.
