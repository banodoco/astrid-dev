# Card check before launch

11 Dec 2026 · [Prepared queue](../tasks.md). All rows also need the lane go and the pre-dispatch path, environment, test and source checks in the queue header. These are dependency findings for planning. Refresh against the actual candidate and [card standard](../../../agent/shared/workstreams/sense-check.md#card-check) before readiness. The dated checks below supersede the original findings for their named cards.

```text
OCD-1 | Design go and source reads confirmed 12 Dec. First card alone after main readiness and claim.
OCD-2 | WAITING on OCD-1
OCD-3 | WAITING on OCD-1
OCD-4 | WAITING on OCD-1
OCD-2a | WAITING on OCD-2, OCD-3, OCD-4 and disposable comparison authority
OCD-5 | WAITING on OCD-2a
RS1 | WAITING on OCD-5
OCD-6 | WAITING on RS1 and v0 ruling
OCD-7 | WAITING on OCD-6 and independent implementation authority and repository
OCD-7a | WAITING on OCD-7
OCD-8a | WAITING on OCD-7
OCD-8b | WAITING on OCD-7
OCD-8 | WAITING on OCD-7a, OCD-8a
OCD-9a | WAITING on OCD-8a, OCD-8b
OCD-9b | WAITING on OCD-8, OCD-8b, OCD-9a
OCD-10a | WAITING on OCD-7a, OCD-8a, OCD-8b
OCD-9c | WAITING on OCD-9b, OCD-10a
OCD-8c | WAITING on OCD-9c and demo disposition
OCD-8d | WAITING on OCD-9c and demo disposition
OCD-10b | WAITING on OCD-9c and demo disposition
OCD-10c | WAITING on OCD-10b
OCD-10d | WAITING on OCD-10c, OCD-8c, OCD-8d
OCD-11a | WAITING on OCD-8c, OCD-8d
OCD-9 | WAITING on OCD-8c, OCD-8d
OCD-10e | WAITING on OCD-8d, OCD-10b
OCD-10 | WAITING on OCD-10d, OCD-10e, OCD-9, OCD-11a
OCD-11 | WAITING on OCD-10
OCD-11b | WAITING on OCD-11
OCD-11c | WAITING on OCD-11b
R | WAITING on OCD-11c
OCD-12 | WAITING on R and accepted distribution terms
```

## Source access check · 12 Dec 2026

The owner authorized investigation and design through RS1. The parent resolved these main heads separately via GitHub. They identify readable inputs for OCD-1. They do not prove an installed combination, compositor behavior or a product baseline.

- [Agent](https://github.com/banodoco/astrid-agent/tree/3bff5f5358fdf89ee5a331245042e56c48838b4e)
- [App](https://github.com/banodoco/astrid-app/tree/ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7)
- [Runtime](https://github.com/banodoco/astrid-runtime/tree/958814ba037c217d4b8435e45a26f330b316a4b5)
- [Timeline schema](https://github.com/banodoco/timeline-schema/tree/8c797753b38849b2afcbdc35db92de610d4b9883)

Before admission confirm worker read access and the exact records base. Verify the source manifest and shot trace manually against the pinned files in addition to the records PR checks.

## 12 December 2026 after the contract merge

[Teimlein #4](https://github.com/banodoco/teimlein/pull/4) landed on the [plan branch](https://github.com/banodoco/teimlein/tree/c2ce80892190a2a6afad81ca34dec2cd60a83d78). The [task run](https://github.com/banodoco/teimlein/actions/runs/49019852699) and [merged run](https://github.com/banodoco/teimlein/actions/runs/49020129734) passed on identical trees. The local rerun passed 66 tests. The [ruling](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7658911742) records the real OTIO 0.18.1 round trips and synthetic sample check. No decoding or installation claim follows.

```text
OCD-7 | Closed after the second Ember result corrected the audio and an X correction resolved the reader failure.
OCD-7a | RUNNABLE on the frozen manifest and example. Ember owns the independent corpus and runner.
OCD-8a | RUNNABLE on the same compact view. Ember owns the identity module and its own synthetic test data.
OCD-8b | RUNNABLE on exact clock inputs. Astra high owns the independent arithmetic and legacy comparison.
```

The three named tests and writable paths are disjoint. No writer owns shared packaging, dependency pins, the profile, the tiny example or another card's fixture. Verify the public host, actual tip, reservations and proof selector before each start.
