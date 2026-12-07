# Tasks — Open timeline format

[Plan](plan.md) · [Inputs](inputs.md)

Draft sequence; no dispatch. Phase A is design and read-only inventory. Later cards describe implementation outcomes to scope, pin and authorize separately; not reservations. Exact commands, repositories, evidence limits and review rounds must be set before dispatch.

**Task ids:** OCD-1 onward (retain existing prefix). **Critical path:** OCD-1 → OCD-2 and OCD-3 and OCD-4 → OCD-5 → OCD-6 → separately scoped OCD-7–OCD-12. **Test inventory:** current timeline schema/conformance, native sheets/show, composition/commit, rendering, resource/variant and pack tests; enumerate at OCD-1.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| OCD-1 Inventory sources, prior standards and overlap | N | — | read-only schema/Runtime/Agent/App and interchange inventory | Pinned traces from stored data to view, edit and render; OpenTimelineIO compatibility and loss matrix; coordinate Plan 106/102 | [ ] |
| OCD-2 Design timeline core and text notation | X | OCD-1 | design timing, nesting, placements, tracks, compositing, transitions | Minimal handwritten example and complex three-shot fixture; resolved timing and effect scope; round-trip oracle | [ ] |
| OCD-3 Design resource references, selection and variants | X | OCD-1 | timeline-side resource identity, file/managed-ID resolver, asset/placement/composition alternatives | Same content by local path and managed ID; relocation/base rules; shared resource, local/default/pinned selection and incompatibility diagnostics | [ ] |
| OCD-4 Design extension and capability boundary | S | OCD-1 | namespaced schema, ports, versions, renderer requirements, optional named controls/defaults/slots/curves, direct file/module references, minimal output/adapter contract and trust | Opaque/alpha visual and audio output, sequence-only producer, explicit upstream inputs; raw timed JS/Python files, none/name-list/full-schema exposure, defaults and multiple media slots, trajectory/cue-driven Mink, Three.js camera/world time, unknown/unsupported extension and non-executing parser; see brief | [ ] |
| OCD-5 Design generic editing tools, validators and conformance | X | OCD-2, OCD-3, OCD-4 | language-neutral API/CLI, grammar, diagnostics, profiles, adapter strategy | Specify parse/format/validate/show/query/edit/diff/render witnesses from two languages; direct text editing and invalid cases | [ ] |
| OCD-6 Independently challenge design and agree v0 | S | OCD-5 | read-only review and decision record | Source-backed reuse and scope assessment; agree smallest useful specification, repo/license, profile and implementation routing | [ ] |
| OCD-7 Publish v0 specification and conformance corpus | S | OCD-6 | contingent standalone spec/fixtures | Normative semantics and expected positive/negative results; versioned compatibility contract | [ ] |
| OCD-8 Implement standalone parser, formatter and validator | X | OCD-7 | contingent reference package | Hand-edit file without Astrid; semantic round trip, canonical formatting and actionable diagnostics | [ ] |
| OCD-9 Implement language-neutral query/edit tools and bindings | X | OCD-7, OCD-8 | contingent CLI/protocol and Python/TS consumers | Both languages inspect and edit the same fixture with identical semantics, explicit conflicts and error handling | [ ] |
| OCD-10 Implement bounded independent rendering and extension witnesses | S | OCD-7, OCD-8 | contingent core renderer and third-party extension | Core render plus transparent/opaque output, audio sync, sequence-only and independent adapter/contribution; raw JS/Python scripts, local path/managed-ID and defaults/overrides witnesses, controlled multi-input source, Mink trajectory/cues, world adapter and independent extension witnesses; unsupported capability refusal and preservation | [ ] |
| OCD-11 Prove interchange adapter and Astrid integration | S | OCD-8, OCD-9, OCD-10 | contingent separately authorized integration | Real supported complex timeline imports/exports, visual/text/API edit parity, loss reports and render witness | [ ] |
| OCD-12 Independent conformance review and handoff | S | OCD-9, OCD-10, OCD-11 | contingent review/evidence | Exact artifact versions, independent consumer, negative cases, documented limits; route future profiles | [ ] |

No code changes, GPU or spend authorized by this planning record. Do not invent a second authoritative editor, renderer platform or resource store. Each implementation tranche needs independently accepted scope and release placement where applicable.
