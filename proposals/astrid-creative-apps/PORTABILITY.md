# Build the same timeline engine for every host

**Proposed requirement for [Plan 102](https://github.com/banodoco/astrid-dev/blob/9a4b4aa63e5b9bf10531af63cc7ba61901c045ed/plans/102-one-timeline-engine/tasks.md#L11-L19).** The same Rust source must build independently for iOS and iPadOS, Android, macOS, Windows, Linux and browser WebAssembly. A small host must be able to evaluate an edit without Python, Node.js, the Astrid app, a desktop service, a network connection or access to a workspace database.

A filmmaker should be able to move a clip on an iPad and get the same proposed timing as in the desktop editor. The existing editor remains the first product. This requirement makes a future mobile client possible while keeping a native interface, device playback and distribution separate decisions.

## What belongs in the engine

- **One set of edit rules.** Pass in a versioned snapshot, edit batch and explicit facts needed for evaluation. Return the candidate change or a structured rejection. Time mapping, validation and edit semantics are shared. Bindings translate values and manage memory.
- **No second writer.** A native phone build has the same preview authority as the browser. The Runtime alone checks current permissions and the project head, commits, issues receipts and updates history. A disconnected preview stays a draft. After reconnection reconcile with the actual receipt or show the conflict.
- **Keep platform work outside.** The host handles UI, gestures, media access, codecs, rendering, audio scheduling and app lifecycle. The browser may use JavaScript glue. Build machines may need Xcode, the Android NDK or packaging tools. Running the library must not require a developer toolchain or an embedded Python or Node.js runtime.

## Evidence by platform

The minimum examples below are proposals. Record the supported CPU architectures, SDK versions and minimum OS versions before claiming coverage. A successful type check alone is insufficient.

| Target | Build and link | Execution evidence |
|---|---|---|
| iPhone and iPad | Build a device library for `aarch64-apple-ios` and a separate simulator library for `aarch64-apple-ios-sim`. Link a minimal Swift caller against each using the Apple SDK. | Run the caller on an iPhone and iPad simulator. Record device results separately. The shared ARM64 device build alone cannot establish either interface or playback quality. |
| Android | Build `aarch64-linux-android` with the NDK. Load the packaged library through a small Kotlin or Java caller using JNI. | Run on an ARM64 Android emulator or device. Identify the actual ABI and API level. An x86 emulator run only proves its own ABI. |
| macOS, Windows and Linux | Build the shared library or link the same crate into a minimal native caller on each desktop system. Record each target triple covered by the [desktop plan](https://github.com/banodoco/astrid-dev/blob/9a4b4aa63e5b9bf10531af63cc7ba61901c045ed/plans/101-native-astrid-application/plan.md#L25-L31). | Run the caller on each declared platform and record what was tested. Keep installation, signing, updates and repair with Plan 101. |
| Browser | Build a browser module for `wasm32-unknown-unknown` with thin bindings. Check its imports and load the release artifact in a minimal page. | Run the same fixtures in Chromium and WebKit without a Node.js process serving as the execution host. Report browser support separately from device support. |

## What should fail the comparison

1. **Visible result agrees but saved intent changes.** Replay a [mounted clip move](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/local/three-products.spec.ts#L1600-L1726) and a Python placement command as separate inputs. Compare each input across targets. Preserve deliberate metadata differences between the two commands. Compare exact times, authored fields, read dependencies and inverse edits.
2. **A boundary changes the answer.** Use the [frozen cases](https://github.com/banodoco/astrid-dev/blob/9a4b4aa63e5b9bf10531af63cc7ba61901c045ed/plans/102-one-timeline-engine/evidence/te-1.md), fractional rates, repeated shot placements, malformed inputs and unsupported versions. Check the same rejection reason and location. Include a large integer that would lose precision if silently coerced to a JavaScript number. Preserve it where the contract permits or explicitly refuse it.
3. **A platform dependency slips in.** Build from the same commit and dependency lock in isolation. Inspect target-specific dependencies, exported interfaces and runtime imports. Demonstrate that a deliberately invalid result fails the comparison. Record a skipped target as unverified.
4. **Preview is mistaken for a save.** Reuse the studio test with a lost reply, an independent edit, restart, exact retry and undo. Only one logical change may be accepted. A late preview cannot supersede a newer revision. Check this through the Runtime separately from the pure engine tests.

## How to fit this into the migration

**TE-2** should define the portable input, result, versioning and ownership rules. The [unmerged provider draft](https://github.com/banodoco/astrid-dev/blob/6a63a82d8e1ec82ffbeae80cd494dfe913f5fd2f/plans/102-one-timeline-engine/evidence/te-2.md#L31-L50) already separates native commits from speculative browser previews. Explicitly cover native clients with preview-only authority.

**TE-3a** should produce the target artifacts from one crate. **TE-5a** should compare normalized results and capture build revision, lockfile, toolchain, platform, artifact identity and test results. **TE-5b** should measure loading, memory, binding overhead and interactive latency on representative data. A fast edit calculation alone says nothing about decoding or drawing a frame.

**Status on 29 December 2026.** This is an addition to the [studio proposal](STUDIO.md) for iteration review. It adds no release gate, product implementation or claim that a platform passed. Keep the [existing release conditions](https://github.com/banodoco/astrid-dev/blob/9a4b4aa63e5b9bf10531af63cc7ba61901c045ed/releases/20.md#L60-L66), [format migration](https://github.com/banodoco/astrid-dev/blob/9a4b4aa63e5b9bf10531af63cc7ba61901c045ed/plans/130-adopt-open-timeline-format/plan.md) and [workspace Runtime](https://github.com/banodoco/astrid-dev/blob/9a4b4aa63e5b9bf10531af63cc7ba61901c045ed/plans/103-native-workspace-runtime/plan.md) intact. The optional [phone trial](projects/phone/plan.md) still owns the question of whether an actual device can review a film well.
