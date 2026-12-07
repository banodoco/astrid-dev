# Tasks — Open creative document formats — architecture and design

[Plan](plan.md) · [Inputs](inputs.md)

Draft outline only; no dispatch. Exact source pins and check commands are set before investigation starts. All scopes below are read-only product investigation plus Dev design/evidence records.

**Task ids:** OCD-1 onward. **Critical path:** OCD-1 → OCD-2 and OCD-3 → OCD-4 → OCD-5 → OCD-6. **Test inventory:** current timeline schema/conformance, native sheet, show, composition/commit, rendering, resource/variant and pack tests; enumerate exact files at OCD-1.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| OCD-1 Pin sources and identify current contracts and overlaps | N | — | evidence inventory; read-only source | Exact refs and traces from stored data to view, edit and render; coordinate Plan 106 | [ ] |
| OCD-2 Explore timeline interchange and composition semantics | X | OCD-1 | design decision on notation, timing, nesting, layers, effects | Complex three-shot fixture with resolved timing and effect scope; round-trip oracle and unsupported-case design | [ ] |
| OCD-3 Explore resources, references and scoped alternatives | X | OCD-1 | design decision on media and variants | Shared media with two timeline uses and non-timeline consumer; pinned/default/local selection and failure oracles | [ ] |
| OCD-4 Reconcile shared/domain boundary, contextual inspection and contrasting writing case | X | OCD-2, OCD-3 | design decision on independent tool and cross-domain reuse | Sentence and word alternatives plus timeline navigation; demonstrate what is shared and what must remain specialized | [ ] |
| OCD-5 Specify independent interchange/tool witnesses and migration alternatives | S | OCD-4 | decision pack and witness specs | E1–E3 positive and negative oracles, reuse/remove/defer ledger, explicit open questions | [ ] |
| OCD-6 Independent challenge and handoff | S | OCD-5 | read-only review and final Dev decision record | Reviewer checks source, scope overlap, abstraction, lossless semantics, safety and routing; document dispositions | [ ] |

No product tests, code changes or spend are authorized by this outline. Record precise focused checks before dispatch; documentation validation applies to the planning records.
