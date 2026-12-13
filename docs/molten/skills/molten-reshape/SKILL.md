---
name: molten-reshape
description: Turn a real limitation into a bounded experiment and optionally a durable reusable invention.
---

# Reshape and solidify a capability

Use during actual work when a creator or user needs a new tool, control or behavior. Read the [phase-change loop](../../foundation.md#the-phase-change-loop) and [design record](../../design-record.md).

Inputs: real task, current work identity and version, existing tool, requested change, supported seam, permission and test constraints.

1. Identify the actual friction and a minimal before/after witness. First try composing an existing capability.
2. Choose a bounded experiment at the correct layer. Record original state, proposed changes, permissions, recovery method and any required approval before consequential actions.
3. Propose or, only if authorized, implement the smallest change through supported interfaces. Keep the work authoritative and preserve concurrent user changes. If a shared invariant must change, stop and return to molten-boundary.
4. Prove the intended task and relevant failures: denied operations, incompatible state, interrupted changes and restoration. Record exact observed results; if tests cannot run, say so.
5. Ask the owner whether to discard the experiment, retain it privately, share it or propose a default. For durable retention define identity, version, dependencies, restoration, compatibility and ownership of data. Do not publish private materials or change the default without explicit permission.
6. Record reusable lessons and update the design record. Preserve the option to reshape a saved capability again.

Output: bounded change proposal or authorized implementation evidence, explicit persistence decision, rollback/restore path and lessons. A working demo is not by itself proof of durability or permission to distribute it.
