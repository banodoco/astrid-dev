# Release 18 qualification — draft bar

The Lead's draft bar for the owner's accepted scope (12 Dec 2026), followed by the [portable generation lane](briefs/portable-generation.md)'s portion. Keep all existing Tier 1 checks including update, rollback, App compatibility, whole-run comparisons, harm review and owner go on exact SHAs. The incoming Lead sets the complete release bar and owns the [qualification plan](../../agent/shared/workstreams/release-qualification.md). No candidate or result is claimed.


## Whole release (Lead draft, 12 Dec 2026)

The baseline is Release 17 as served. Every row runs on the frozen, installed candidate; an unrun row is reported as unrun, never as passed.

1. **No harm against Release 17:** install, update and rollback; open, edit, save and render existing projects; Pinokio and fully local use unchanged. New failures by test id against Release 17's own runs.
2. **Sealed box (Plan 15):** on a GitHub Actions Linux KVM runner, Astrid in the OpenShell box cannot read a planted file, key or network endpoint outside the box, while editing, import, opt-in generation, render and update still work. Each Plan 123 item ships only with its own proof; a cut item is listed as not shipped.
3. **Update on older Linux (Plan 30):** Update and rollback on Ubuntu 22.04 and Debian 12 systemd, after Release 17 is published, with truthful update direction.
4. **Portable generation:** rows 1–4 below. Paid trials and the GPU gate need the owner's separate spend and machine authority; paid rented execution stays disabled and must refuse before any transfer or spend.
5. **H3:** if Plan 107 lands, the H3 journeys of Release 17's bar still pass with it.
6. **Measurement:** re-measure the installed Release 17 product with Plan 85's method as a non-gating baseline (owner, 25 Nov 2026).
7. **Sweep:** Plan 135's fixed-checks join the regression run; the sweep itself gates nothing. The timeline format qualifies separately in its own repository.

## Portable generation (lane draft)

1. Preserve the served baseline and full [GPU gate](../../agent/shared/workstreams/gpu-validate.md), including every installed default, H3, failure behavior, local and rented paths, real reset, warm storage and cleanup. Record served and candidate versions, regressions and unrun cells separately.
2. Before the freeze, the Qualifier pins Q2 on the Plan 34 branch, replays its positive and negative fixtures and records SHA and acceptance on the release board. This proof check consumes no formal review round. The Lead freezes an installed candidate including IP4 and MIX and its expected inventory independently of the Qualifier's observations. The offline evidence PR can land after the trials. Its code never changes the tested product. Record exact checkout, package, worker, recipe, pack and fixture identities.
3. With separate authority and bounded exposure, execute [A–G](../../plans/34-real-gpu-proof/evidence/qualification.md). Stop on uncertainty. Require a verified project video, cost reconciliation and final resource census. Require refusal before billing for unsupported or changed selection. An interrupted paid attempt cannot cause a second submission. Require separate managed image and music receipts and both local and rented directions for the hybrid journey. A missing required case blocks the claim.
4. Changing a shared pin invalidates dependent evidence. Repeat the affected baseline, controls, composition and author journey together on the frozen candidate. Hand signed observations to Q3, then review and land the Dev record. The Qualifier reports the installed verdict and the Lead decides whether to seek a scope cut or proceed to the remaining release gates. No plan completion or simulation substitutes for this verdict.
