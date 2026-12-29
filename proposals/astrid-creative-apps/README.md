# A shared engine for today’s Astrid

**Proposal for iteration review · 29 December 2026 · Draft 3**

> Open yesterday’s project, move a clip, have the agent make a separate change, then close and reopen Astrid. Undo your move. The agent’s change stays. The exported film still matches the cut you chose.

**Start with [the existing app and editor](STUDIO.md).** Keep the studio, React controls, Remotion preview, Python tools and existing projects. Put the same timeline rules underneath the browser and the Runtime. Use the existing editor to judge whether that worked.

**First decision for review.** Make the current editor’s drag, save, recovery and export tests the starting point for the migration in Plans 100, 102, 129 and 130. Keep the independent client small enough to test the public interface. Defer the four product ideas below. The migration is worthwhile even if none of them ships.

**One engine across platforms.** Add a [portable build requirement](PORTABILITY.md) to Plan 102. Build and exercise the same timeline rules on iOS, iPadOS, Android, macOS, Windows, Linux and browser Wasm. The full mobile app remains a later product decision.

## What changes first

| For creators | For the team |
|---|---|
| Keep opening, editing and exporting current projects. | Replace duplicate editing rules in stages. Compare on copies, with one writer per workspace. |
| Keep the same agent tools and controls. | Check edits, permissions, history, undo and recovery across the app and Python. |
| Keep working while a save is in flight. | Preserve local interaction, drafts and safe retries. Measure responsiveness against the installed build. |

## Read in this order

1. [Current studio migration](STUDIO.md) traces the existing tests, what to replace and how to prove a safe switch.
2. [Build sequence](ROADMAP.md) places the work in the existing projects. [Codebase map](review/SOURCES.md) links to the source.
3. [Vision and architecture](VISION.md) describes the longer-term opportunity. [Six further examples](review/ACCEPTANCE.md) test compatibility and possible extensions.
4. [Review questions](review/DECISIONS.md) lists the choices that could change the proposed scope. There is also a [single offline reading copy](review.html).

## Later options

A filmmaker could share a transcript view and a player. Another team could fork that app into a shot list, keep the same editing rules and bring its own footage. Revisit these briefs when the studio works on the shared engine and a specific need justifies the extra work.

| Proposal | Smallest useful result | Where it fits |
|---|---|---|
| [A · Play a cut outside the editor](projects/player/plan.md) | The same version of a cut plays in the studio and a small independent client. | New player package if the current public entry point cannot deliver this alone. Reuse 24, 100, 102, 128 and 130. |
| [B · Browse mixed work quickly](projects/overview/plan.md) | A gallery of takes, edits and stills loads incrementally and activates only what is in use. | New cross-media view if the work exceeds a gallery change. Reuse 80, 86 and 131. |
| [C · Share and fork a creative app](projects/fork/plan.md) | A second author changes a review tool and runs it against their own project. | New distributable example built on 41, 45, 46, 49 and 142. |
| [D · Review one film on a phone](projects/phone/plan.md) | A read-only, real-device trial checks remote access, playback and recovery. | Conditional. Keep it a qualification case under existing delivery work if that is sufficient. |

**A–D are proposal labels.** No plan numbers, owners, milestones, review budgets or release slots have been assigned. Each project folder has a plan, inputs and a draft task table. The roadmap suggests where existing projects could take on the other work. The GitHub issue is the place to revise scope. This package grants no implementation, publication, migration or spending authority.
