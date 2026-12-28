# Build small creative apps on Astrid

**Proposal for iteration review · 28 December 2026 · Draft 1**

> A filmmaker sends an editor a tiny app for comparing takes. The editor opens the chosen cut, checks a line against the picture and moves one clip. The filmmaker sees the same edit in Astrid. Another team forks the little app to make a shot list. They inherit the editing behavior and bring their own footage.

This is the end state I would design for. Astrid remains a complete, polished studio. The people building a focused experience can take a player, a control or just an operation. They can choose a different interface and still exchange the work.

**Decision for this review.** Keep the current migration. Use the existing independent-client work to prove one real edit first. Consider three additional projects and one conditional device trial. The simplest useful outcome is a working review player outside the editor. Everything beyond that should earn its place.

## What changes for a creator

| Today’s question | Experience to aim for | Evidence that would convince us |
|---|---|---|
| Can I open this quickly? | A gallery shows useful, correctly labelled pictures before the full editor loads. | A cold open transfers only the needed representations. An idle card starts no player. |
| Can I trust a trim? | My drag, a Python script, a forked app and the final film agree on where a shot ends. | Run the same cut, conflict, undo and replay against the current engine and the proposed one. Check picture and sound. |
| Can an agent make my tool? | It reuses existing operations, adds a control and shows me what it changed. | Replace a tool during use, deny an unauthorized job and revert to the last good version. |
| Can I give someone my interface? | They get the tool choices and defaults. I choose separately whether to share media. | Rebuild it on another machine with different footage and no access to the first workspace. |
| Will it travel? | A phone can review a permitted cut with a touch interface. | Test a real device with two film revisions, a disconnect and revoked access. |

## Read in this order

1. [Vision and architecture](VISION.md) explains what should be shared, what stays local and why Rust belongs in some parts of the stack.
2. [Build sequence](ROADMAP.md) places the work against existing projects and identifies the next deliverables for App, Agent and Runtime.
3. [Codebase map](review/SOURCES.md) connects the proposal to the current source, gaps and tests. [Acceptance examples](review/ACCEPTANCE.md) define the scenarios to share across teams.
4. [Review questions](review/DECISIONS.md) lists the choices that could change the proposed scope. There is also a [single offline reading copy](review.html).

## Candidate projects

| Proposal | Smallest useful result | Where it fits |
|---|---|---|
| [A · Play a cut outside the editor](projects/player/plan.md) | The same version of a cut plays in the studio and a small independent client. | New player package if the current public entry point cannot deliver this alone. Reuse 24, 100, 102, 128 and 130. |
| [B · Browse mixed work quickly](projects/overview/plan.md) | A gallery of takes, edits and stills loads incrementally and activates only what is in use. | New cross-media view if the work exceeds a gallery change. Reuse 80, 86 and 131. |
| [C · Share and fork a creative app](projects/fork/plan.md) | A second author changes a review tool and runs it against their own project. | New distributable example built on 41, 45, 46, 49 and 142. |
| [D · Review one film on a phone](projects/phone/plan.md) | A read-only, real-device trial checks remote access, playback and recovery. | Conditional. Keep it a qualification case under existing delivery work if that is sufficient. |

**A–D are proposal labels.** No plan numbers, owners, milestones, review budgets or release slots have been assigned. Each project folder has a plan, inputs and a draft task table. The roadmap suggests where existing projects could take on the other work. The GitHub issue is the place to revise scope. This package grants no implementation, publication, migration or spending authority.
