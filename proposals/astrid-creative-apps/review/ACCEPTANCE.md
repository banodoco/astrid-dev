# Six additional acceptance examples

Run the [current studio comparison](../STUDIO.md) first. Use the first two examples below to extend the existing compatibility checks. Use the later examples for the tools and products they name.

These are proposed checks using generated material. The [source inventory](SOURCES.md) identifies current tests. The examples below define what a future implementation should demonstrate. A run records the exact client, dependency pins, fixture revision, access scope, environment, request, observed result and remaining exclusions. Keep credentials and creator files out of evidence.

## 1. A clip moves once

**Applies to Plan 100, then 102, 130, 103 and project C.** Start from the [existing disjoint-move example](https://github.com/banodoco/astrid-runtime/blob/0ba56ac989dba31c8d731a980f5e59f0e87708be/tests/test_timeline_commit_integration.py#L475-L509). Use a disposable populated film with two parent audio clips, called `music-bed` and `music-other`. The test harness owns setup. A minimal TypeScript test client built separately from the studio receives an authorized session and resource identity through the supported path.

1. Read the timeline head and identify the first clip. Request a move to one second with the exact base revision and publication through `commitTimeline`. Drop the reply after acceptance.
2. Repeat that request with the same idempotency key. Read history and the exact accepted revision through public calls. Expect one logical change and the original receipt. Repeat with a different body under the same key. Expect refusal and the same history.
3. Reopen through Python and the regular editor. Check the same clip, position, undo target and accepted publication. Exercise a conflicting move against the old base. Preserve the newer value. From a separate reset use field merging and move the other clip. Preserve both compatible moves.
4. Repeat with revoked permission, a different project and an unsupported protocol version. Observe no side effect. A dry run still needs write permission under the [current route](https://github.com/banodoco/astrid-runtime/blob/0ba56ac989dba31c8d731a980f5e59f0e87708be/contract/openapi/workspace-v1.yaml#L374-L424). Verify that a read-only viewer never calls it.

Run the worker test separately. Claim a small synthetic task, lose the worker, recover according to policy and refuse a late result under the old lease. The second client reads the selected output and receipt. Confirm no duplicate task, job charge or published result. No paid service is required for this fixture.

## 2. A repeated shot and one sound bed

**Applies to A and D, with Plans 102, 129 and 130.** Reuse [Café twice](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/129-open-creative-documents/acceptance.md#L17-L35). The input plate has visible integer frame labels, 24 frames per second, 48 kHz audio, two uses of the same shot and an optional unknown field. Each use starts at source frame 24. Remove twelve frames from the end of the second placement alone. Begin with a prebuilt after-state for the player until authoring supports the edit.

| Timeline frame | 71 | 72 | 131 | 132 |
|---|---|---|---|---|
| Expected source label | 95 | 24 | 83 | Black |

The six-second timeline remains 144 frames long. The final 12 frames are black. The score continues unchanged for 288,000 samples per channel. Compare decoded output and the selected subrange against the whole. Deliberately change one expected label to ensure the checker fails. Confirm the first placement and optional field survive reopening.

At 24000/1001 fps, 60 frames take 2502.5 ms. Verify exact arithmetic or an explicit refusal on an older path. Never silently round an authored boundary. During rapid seeking, delay an old frame and then change the cut. Only the current revision and request may take over the screen. A missing required effect must be visible as an unsupported result unless a faithful current fallback exists.

## 3. A hundred objects, only two active

**Applies to B and the 86 measurement work.** Generate 40 stills, 30 video takes with two variants each, 20 saved cuts and 10 audio items. Include duplicate references, one inaccessible object and one old thumbnail. Start with ten visible cards in a fixed-size viewport and a declared prefetch allowance. Compare a ten-item control with the full set using the same first ten items.

| User action | Assert first | Measure separately |
|---|---|---|
| Open an overview | Zero video players for inactive cards. No automatic generation or writes. Label source, composed, missing and restricted data. | Network requests, full objects, initial bytes, first useful card and memory. |
| Select and compare | One active player, then two. Only the focused one is audible. | First correct frame, dropped frames, audio drift, decoder count and memory. |
| Scroll quickly and change source | An obsolete response cannot replace a different card or variant. Bound work to the visible set, declared prefetch and active views. | Cancelled work, peak live requests, cache reuse and recovery. |
| Close views and repeat | Release active players and references. No stale playback or monotonically growing live resource count. | Retained memory after repeated cycles on the same device. |

A hundred simultaneous live feeds would require its own hardware target. This test answers whether the cost follows the work the user is doing.

## 4. A tool consumes work made by another tool

**Applies to 45, 46, 104, 131, 142, 144, 149 and C.** Make a known beat grid with points at 0.5 and 1.0 seconds of a source used once at 2.0 seconds with no trim and normal speed. The visible cues must be at 2.5 and 3.0 seconds. A script and the music control must identify the same source revision. Replace that source. Invalidate dependent results, retain pinned output and refuse any unsupported new time mapping.

Ask an agent to open the existing control while another panel is being dragged. Target the correct session, wait or refuse safely, acknowledge the actual outcome and restore the previous layout. Changing layout alone must produce no film revision or paid task. Connect, disconnect and undo the authored binding separately.

Pass a prior output to a deterministic local finishing action with [an existing media handle](https://github.com/banodoco/astrid-agent/blob/4688eb0999fbb744a7692492faac47130e22b862/astrid/sdk/media_handles.py). Exclude thumbnails and logs. Stop the initiating agent after admission. The replacement agent must retrieve its task, destination and public status without private reasoning, credentials or a second dispatch. Verify one result refers to the same input bytes.

## 5. Fork the app, then share a film separately

**Applies to C, 41, 47, 49 and 137.** Use two clean workspaces with different media. The second author receives only application source, declared package versions, license details, a generated fixture and sample defaults. Inspect the distribution for private paths, live project identifiers, grant records, media URLs, tokens and undeclared code. Require an explicit selection of local resources.

Run without one optional feature, install an incompatible dependency, and simulate a bad trusted update. Keep the last working view or clearly refuse. A superseded callback must fail. A synchronous infinite loop calls for isolation and a watchdog before any untrusted execution claim. A React error boundary alone cannot prove containment.

Only in a second action export selected content with the current archive mechanism. Reopen on a copy, verify included dependencies, transcript choices, extension data and reported exclusions. Verify the original workspace remains unchanged. Remote fork-and-return under [148a](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/148-personal-cloud-workspaces/tasks.md) is a separate trial.

## 6. A phone loses access halfway through playback

**Applies to D.** First test the synthetic asset locally on an actual device. Record the OS, client, media profile and whether the app was cold or resumed. Check the numbered cut, portrait and landscape controls, focus, suspension, audio recovery and memory. A desktop viewport emulation can validate sizing only.

For a separate connected case, grant read access to film A. Deny film B, edits, installation and task admission. Suspend the client while A changes, then reconnect. Announce the version change. Revoke access while a seek is pending. The session must stop obtaining new media and reject late results. Record policy for cached content and show the loss of access. Never claim that revocation can remove a copy previously exported to another device.

## Which numbers can drive an architecture decision?

Use the same compiled build configuration, hardware, asset set, history depth, load and cache state. Alternate trials, include warm-up, record raw samples and separate cold from warm. Declare the target, supported devices, acceptable variance and stop condition before running a comparison. Report p50 and p95 alongside the number of observations and misses. If there are too few samples for a meaningful tail estimate, show the individual times.

Check the instrument with known zero and ten stalls and deliberately slow one frame. Separate input time, local evaluation, actual presentation, durable save and export. A moving player clock or a mounted DOM element alone does not establish a correct image. Adopt a new backend only if it improves the measured user problem or supplies a required capability while preserving picture, sound, permissions and recovery.
