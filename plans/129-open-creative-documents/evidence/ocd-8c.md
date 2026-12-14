# OCD-8c composition rulings

**Card:** OCD-8c, extend composition evaluation (route X, GLM-5.4 via Modal, attempts x1 and x2).

**Merged:** Teimlein `release/18/plan-129` at [`2f3c8206`](https://github.com/banodoco/teimlein/commit/2f3c8206c77886acba8f73362a2b770ef2e95e52), [Teimlein #15](https://github.com/banodoco/teimlein/pull/15).

**Proof:**
- Combined hosted run [49051602839](https://github.com/banodoco/teimlein/actions/runs/49051602839) on the merge. 523 local tests pass.
- Accepted on #4084 after two independent checks: [HOLD](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7663557262), then [ACCEPT](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7663669460).

## Layer order

**Ruling** (orchestrator technical decision, 13 Dec 2026): picture tracks stack in film order, and **later tracks draw above earlier ones**.

- **Why:** the first attempt stacked the first track on top, which is the opposite of the accepted reference renderer (`open_timeline/render.py`, which writes tracks in order with later ones overwriting earlier ones) and of the §5.1 OTIO profile (film tracks exported in order into a `Stack`, where later children draw on top). One document would have stacked differently depending on the tool.
- **What changed:** the Winter fixture now orders its tracks background, picture, reflection, foreground, titles, music. The spec is silent on this point, and the ruling changes no wire field.
- **Revisit when:** a spec revision states stacking order explicitly.

## Composition extension

Effects with targets, scopes and ranges, curves, opacity, `transform.position`, `color-grade` and `dissolve` transitions with explicit handles all live in the namespaced §10.2 extension `teimlein.compose`.

- **Decision:** they are accepted as an implementation extension of the reference evaluator. They are not a v0 wire claim, and they go beyond the §13 renderer claim (`gain`).
- **Owner visibility:** this is flagged to the Release 18 Lead. Promoting any of it into the portable wire needs a separate proposal within the existing review budget.

## Carried forward

- **Stage precedence:** compose validation reports the first fault in object order, not §7 stage order.
- **Long handles:** a handle longer than its neighbour can hide a third placement without a diagnostic.
- **First frame:** `source_at_first` is null when the first frame falls in a draft body clip.
- **Grade scope:** shown at the target level in the evaluation plan. It needs no pixel proof until a renderer consumes the plan.
