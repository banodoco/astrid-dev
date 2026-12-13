# Plan 25 · independent planning check · 11 Dec 2026

**Verdict:** ACCEPT after correction. The first reviewer returned HOLD.

An independent GPT-6.3 Astra session checked `69b9f76c` against Dev `373d248f`, Agent `fc7f5221` and Runtime `6887d5ff`. The design distinguishes managed model operations from worker placement. The findings below use the original tasks.md line numbers.

1. Blocking · 17–18, 26. The audio action required fal credentials and destinations even for WaveSpeed, so an HTTP double could pass while admission failed. **Adopted.** API1 owns backend-specific policy. API2 exercises real enforcement with only the selected credentials and a cross-provider refusal.
2. Blocking · 19–21. A renderer selector cannot choose a machine. **Adopted.** RT1 owns the public destination option, guide, capability inputs, helper packaging and installed preview checks.
3. Blocking · 16, 18, 26. Waiting for completion before recording an ID loses a recovery window. **Adopted.** Persist host acknowledgement before polling. Distinguish lost submission with no recoverable ID from a known ID after restart.
4. Optional · 20, 27. The proof could miss intervening edits. **Adopted.** Restart between verified return and publication, preserving the newer edit.

**Fresh recheck:** ACCEPT. A separate Astra session checked all three blockers at `91b9f00d`. Planning only. The [lane check](../../../releases/18/evidence/portable-generation/sense-check.md) covers the cross-plan joins.
