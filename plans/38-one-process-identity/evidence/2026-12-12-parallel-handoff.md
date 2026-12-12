# Independent sequencing check, 12 December

Scope is the [four assignments](../tasks.md#release-17-parallel-recovery) under the [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7652685796). Independent Astra High reviewed the task and brief changes. This checks ordering and dispatch only. No product review round or production admission.

**ACCEPT at 59c0576** after HOLD on 15e0479.

1. Blocking, resolved. With L7 and RS1a closed, a prose hold on 38-L9 left it eligible after a reservation release. Use the machine-readable blocked prefix and retain the original holder. The reviewer simulated release and confirmed the card stays unavailable. Only a fresh bounded handoff can authorize local writer isolation.
2. Nonblocking, resolved. Restore the Linux, macOS and Windows test inventory to D. Preserve the existing same-pair Windows qualification gate.

[Core verified the four starts and coordinator](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7652661999). The first [two counterexamples](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7652643848) keep the conflicting edits on hold.
