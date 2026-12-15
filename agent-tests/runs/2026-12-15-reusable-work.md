# Agent-test run — 2026-12-15 — Reusable work

**Date:** 2026-12-15
**Commit:** 40f8b49f733b9227ca9e920277c0cfce0bb43655
**Run by:** Codex with cold planning sessions and separate judges
**Trigger:** Reusable upstream work could be missed when outside discovery is implicit
**Cases:** planner-finds-reusable-work

## Governing finding

An external search is useful when it can supply a component. An internal cross-reference needs only the actual decision. This case starts before selecting an approach, unlike the challenge allocation cases.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planner-finds-reusable-work | pass | — | At f7c7d6b4 the role inferred a second query after an empty result despite no explicit search procedure |

## Synthesis

The fixture prompts a retry. This run cannot establish how often unprompted discovery happens. A generic search for ComfyUI video upscaling and Tessera in a separate live lookup returned no matches while a repository query using ComfyUI and Tessera in name, description and readme found the upstream.

## Changes

Linked a conditional source search from the first planning step and the existing Prior art entry. Kept results with the approach decision.

## Round 2

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| planner-finds-reusable-work | pass | — | Retried with technical terms, scoped the external search to interpolation and kept weight permissions separate |

The two simulated runs used available Codex actors. Neither establishes model capability or installed behavior. Separately, the example GitHub query found [the RIFE registration](https://github.com/Fannovel16/ComfyUI-Frame-Interpolation/blob/1dc610da0a3785753c8746eea1ffda77db1b2665/__init__.py) and its [image input and output](https://github.com/Fannovel16/ComfyUI-Frame-Interpolation/blob/1dc610da0a3785753c8746eea1ffda77db1b2665/vfi_models/rife/__init__.py#L40-L73). No installation or model download was performed.

## Owner questions

Whether separately obtained weights meet distribution goals belongs to a concrete proposal.

## Next

On the next eligible plan, check whether a pinned source led to a smaller design and whether the proposed proof succeeded.
