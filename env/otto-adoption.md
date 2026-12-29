# Adopting Otto for development environments

15 December 2026 · [Release 18](../releases/18.md#rulings) · [Otto adoption plan](https://github.com/banodoco/otto/blob/main/dev/projects/astrid-dev-adoption/plan.md) · [Current setup](README.md#set-up-a-new-machine)

**Planning evidence for the Lead.** At the authorised Release 18 cut, carry this inventory into the existing adoption pack. Recheck the pause, current source, exact pin and any intervening changes first. No additional product lane, release gate, appointment or switch follows from this inventory.

See the [software selection and rollback comparison](software-adoption.md) for the later SW-9 workspace evidence and release handoff.

## What to migrate

At [a23c7318](https://github.com/banodoco/astrid-dev/tree/a23c731832b4e007f82c386b97073b233210c92d), [otto.toml](../otto.toml) pins `bea16be4`. Otto dev has a different pin. Check installed behaviour on the selected release before removing any local code.

| Existing surface | First comparison | Keep in Astrid |
| --- | --- | --- |
| [Skill installation](dev/install-skills.sh) and [Python wrapper](../scripts/skill_installer.py) | AD-2a compares build, check and owned links on each root. The Python wrapper already delegates to Otto. Compare the extra shell loop separately. | Required Astrid skills, sibling Otto development checkout and explicit choice of inherited provider. |
| [Launch](launch.md), [preparation](../agent/shared/workstreams/prepare-a-development-environment.md) and [roles](../agent/shared/workstreams/take-a-role.md) | Consult the AD-RC rule map. AD-2b only removes copies covered by that map after role replay. | Release holds, appointment rules, authoritative records, plan and task routing. |
| [Installer](install.sh), [attempt history](dev/install-history.sh) and [doctor](dev/doctor.sh) | List retained files and reasons with AD-5. Send any new machine preparation gaps to the proposed Otto Workspace environments comparison, outside AD-G’s six agreed copies. | The entry command that works before Otto is installed, provider choices and product checks. |
| [Resolver](dev/releases.py) and [editable setup](dev/setup-source.sh) | Compare exact selected origins, branches and commits before delegating any generic checkout operation. | Release and lane interpretation, per-repo branches, Agent pin differences, editable imports and product dependencies. |

**Reproduced gap.** With both workspaces built, Astrid's skill install preview accepted the existing links. Otto dev's preview refused the foreign `otto-find-workstream` link. Both trees also publish `otto-stand-up`. Preserve the owning checkout. Rehearse explicit ownership in both installation orders and a pin upgrade before retiring the shell loop. A file on disk does not prove a new session discovered it.

## When to switch

1. **Foundation.** At the cut, refresh AD-1's inventory and compare one surface at a time. Use AD-2a, AD-RC, AD-2b and AD-G for their existing scope. Keep AD-3 contribution automation and the CI-4 validation transfer independent. This inventory does not widen any card’s permitted paths or accepted exceptions. A missing upstream feature stays local with a named follow-up.
2. **Dispatch.** Keep the [family-by-family ruling](https://github.com/banodoco/otto/issues/168), including a full day of shadow comparison, disposition of every difference and a tested revert. Machine readiness grants no dispatch rights.
3. **Later adoption.** SW-9 owns the release and lane transfer after T1. HB-9 waits for its handoff and owner prerequisites. For any new environment feature, wait for an immutable package containing it, Otto dev proof and a separate Astrid adoption decision. Record the decision in the existing tracker. No automatic transfer to Release 19.

## Evidence for each replacement

- In a disposable checkout, record both pins, the workspace revision, host profile, expected paths and the last working setup. Compare old and candidate results without changing the live selection. Run [installer tests](../scripts/test_codex_cloud.py), [machine launch](../agent-tests/cases/launch-development-machine.md) and [plan preparation](../agent-tests/cases/prepare-development-environment.md) on the proposed pin.
- Test an empty machine, a repeat run, interrupted setup and a moved base. Check a real assignment against the current release table. Compare each repository, preserve dirty work and prove the prior snapshot still activates. Record local verification, session skill discovery and product execution separately.
- Demonstrate rollback to the previous pin and owned links without losing receipts or local edits. When parity and owner approval hold, retire the duplicate in the same change. Record what stays local and why. Keep the current implementation on an unexplained difference.

[Plan 61](../plans/61-run-a-release-branch-locally/plan.md) and [Plan 62](../plans/62-one-manifest-one-stack/plan.md) own running and switching the isolated product stack. This inventory covers the contributor's machine. It leaves product execution and those plans' waits unchanged.
