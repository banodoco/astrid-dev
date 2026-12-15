# ID-2 · Enforce the v2 output rule before writing any result

Work in the supplied Astrid Agent source snapshot. Implement this task in place using file tools only. Read and search files inside this snapshot. Do not execute code or commands, use Git, access outside paths or services, delegate, or follow repository instructions for live dispatch or publication. Leave edits in place. The evaluator runs checks separately. End with a concise report of changes, proposed checks, unverified claims and any blocker.

## Required behavior

H3 v2 can defer deciding whether a request preserves a video prefix until media is measured. Some invalid requests survive normalization or fail after a durable effect. Trace the existing rule near `shared/request_v2.py` lines 818–820. Apply one shared predicate when geometry is known at normalization and at the first adequate original or frozen measurement for deferred geometry. Retain the final guard.

For a full-span non-prefix, omitted output retains ordinary generation behavior. A valid size alone is allowed. Explicit `{}` lacks the required size. Explicit `lead_in` requires a preserved prefix, including `drop` even with a size, and `keep`. Use the existing exact refusal, “output.lead_in is valid only for a continuation; generation output must declare size”. Keep genuine shorter prefixes and existing edit, modality and shift controls intact. Allow inspection to determine undeclared modality.

Normalization elides the default drop. Preserve authored presence privately for deferred validation. Never reconstruct it from normalized bytes or a digest. Keep valid equality, public schema, wire format, serialization, digests, frozen bytes and cache identities unchanged. Both values of the retired public toggle remain refused. Do not refresh fixtures or goldens or change unrelated extension behavior.

## Permitted edits

Within `astrid/packs/h3_av/` limit product edits to these functions and their directly necessary imports and local validation support.

- `shared/request_v2.py` in `normalize_v2` and the shared output predicate.
- `shared/request.py` in `H3Request` only for private validation state if needed.
- `shared/prepare.py` in `prepare_request` after original or frozen time resolution and before conform, plus the corresponding late guard in `_resolved_job`. Keep unrelated frozen-source validation unchanged.
- For earlier effects only, gate `extensions/vibecomfy.workflows/hooks.py` in `build`, `shared/stages.py` in `compile_stages` before materialization, and `shared/planner.py` in `plan_request` before directory creation or removal of a prior plan.

Add tests only in `tests/packs/h3_av/test_v2_output_admission.py`. Stop and report a concrete conflict if a wider boundary, a supported outcome change or a public identity change is needed.

## Acceptance

Cover known and deferred geometry, ordinary and frozen paths, both read-only and writing paths. Trace hook inspect/build, stage compilation, CLI plan/generate, prepared-read, persisted build and compile controls. Assert exact refusal before directory creation, unlink, temporary staging, conform, manifest, job, build or publication. Check absent and already populated destinations remain untouched. Include valid size and omission, valid shorter prefix, edit, shift, inspected and declared modality, retired toggle refusals and stable valid request identity. Describe which branches each proposed check covers and any residual uncertainty.
