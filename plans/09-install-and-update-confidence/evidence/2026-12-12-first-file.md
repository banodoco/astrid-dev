# Plan 09 first file allocation

## Decision

Keep [09-B3 stopped](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7653678349) with its original holder. The Lead owns design work. B4, the pin, machine changes and a new matrix remain closed. No installer or distribution change is authorized.

## What failed

[Six local fixtures](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7653668820) used App 832a7c02 on Darwin arm64. Both manifest routes had a control, a denied reservation and a failed downloader child. The latter two grew install.log with an unlinked temporary file still open, even though no download file was created. Shell redirection at public/install lines 83 and 94 precedes the reservation at line 34. These fixtures used a controller double and precreated directories. They show the gap in download-only enforcement. They establish neither ordinary installation nor a physical limit.

Moving those two redirects leaves the version probe, setup, Python and progress writers at lines 88, 95, 99 and 151. PowerShell can create compiler scratch at line 106 and append child diagnostics at lines 164–167 and 202–203. That Windows finding is from source inspection. The Linux paths and second Mac architecture were not exercised in these fixtures. Under [D9](../inputs.md#owner-decisions), count measured directory and filesystem metadata once per destination and eligible revision. Log contents are file data.

## Next design check

The [earlier comparison](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7647716912) found no verified allocation domain already active before either interpreter and inherited by all descendants. A receipt, free-space check or file-length cap cannot establish that property. Do not repeat the same quota survey.

Evaluate a design in which one controlled writer creates all installation files from prebuilt, revision-bound outputs. The following are requirements for a proposal, not measured capabilities.

1. Trace the existing cold command to the first transfer, setup and Agent handoff. Identify how the writer itself becomes available before any uncovered download, compiler scratch or log file. Account for supplied manifests, existing uv and saved URLs that still fetch current bytes.
2. Keep early diagnostics in bounded memory. For every file, identify the producer of a defensible physical allocation bound and the mechanism enforcing it before creation or growth. Include the writer’s own reservation cost. Any independent child writer without coverage defeats this design.
3. Group aliases by actual destination volume. Reserve against concurrent installs and live overlap, including open unlinked files. Preserve the same balance across Agent handoff, expansion, caches, update, rollback and recovery. Reject missing bounds or lost accounting.
4. For each of the five targets, identify the first operation for which this is possible or the exact missing mechanism. A proposal fails if a shared destination short by one allocation unit can incur file growth before refusal, or if sufficient space cannot support ordinary cold setup and overlapping updates.

The Lead can reopen a bounded check when a concrete writer, revision-bound producer and enforcement mechanism meet these conditions. It requires an explicit instruction replying to the [holder’s stop](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7653668820) followed by fresh admission. Escalate to the owner before changing distribution, requiring a preinstalled or privileged component, reducing the target set or weakening D9.
