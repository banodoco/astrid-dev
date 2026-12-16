# README handoff for Steerable Motion

EX-2 prepares the following opening and legacy section for the new root README. This is a draft for the repository transition. The existing repo still contains ComfyUI nodes. Replace every example revision with the actual frozen legacy commit, verify the links and add the published branch and release tag links before switching. Keep the Astrid quickstart directly after the opening notice. Put the legacy section below that quickstart.

## Opening notice

> **Steerable Motion is now an Astrid pack.** Already using the ComfyUI nodes? Updating to this version removes those nodes. [Use the original ComfyUI version](#use-the-original-comfyui-version) for existing workflows.

## Use the original ComfyUI version

If your workflow already works, keep your current ComfyUI setup and exclude Steerable Motion from automatic updates. The Astrid pack has a different installation process. A fresh install or recovery of the original nodes uses the [frozen ComfyUI source](https://github.com/banodoco/Steerable-Motion/tree/1b18a647f70528076156d6b9867d4684bab0e148).

1. Stop ComfyUI. Back up your workflows and move any existing `custom_nodes/Steerable-Motion` directory, including local changes, to a safe location outside `custom_nodes`. Keep your working Python environment and model versions.
2. In a separate staging folder, run the commands below. Check that the last command prints `1b18a647f70528076156d6b9867d4684bab0e148`.

```sh
git clone --no-checkout https://github.com/banodoco/Steerable-Motion.git Steerable-Motion
git -C Steerable-Motion switch --detach 1b18a647f70528076156d6b9867d4684bab0e148
git -C Steerable-Motion rev-parse HEAD
```

3. Use your ComfyUI Python interpreter to install the pinned checkout's [requirements](https://github.com/banodoco/Steerable-Motion/blob/1b18a647f70528076156d6b9867d4684bab0e148/requirements.txt). For example, with the ComfyUI environment active, run `python -m pip install -r Steerable-Motion/requirements.txt` from the staging folder. If you use a portable installation, use its bundled interpreter. Move the verified folder to `ComfyUI/custom_nodes/Steerable-Motion`. Keep just one copy under `custom_nodes`.
4. Restart ComfyUI. Search for **Batch Creative Interpolation** or **WAN Input Frame Number**. If neither appears, check the startup log for the node import error, confirm the revision and confirm which Python installed the requirements.
5. Open an existing workflow or download a sample below and drag its JSON into ComfyUI. Select your own images in the image loaders and choose the matching local models. Install the other nodes required by that workflow, then restart if needed. Avoid bulk updates or reinstalling Steerable Motion from the default branch.

| Sample workflow | What to look for |
| --- | --- |
| [Wan VACE Travel](https://raw.githubusercontent.com/banodoco/Steerable-Motion/1b18a647f70528076156d6b9867d4684bab0e148/demo/Vace_Travel.json) | Set your anchor images. Check for WAN Input Frame Number and WAN Video Blender. |
| [AnimateDiff Smooth n' Steady](https://raw.githubusercontent.com/banodoco/Steerable-Motion/1b18a647f70528076156d6b9867d4684bab0e148/demo/steerable-motion_smooth-n-steady.json) | Choose your image sequence. Check for Batch Creative Interpolation and IP-Adapter Configuration. |

[Original instructions and credits](https://github.com/banodoco/Steerable-Motion/blob/1b18a647f70528076156d6b9867d4684bab0e148/README.md) · [All original demos](https://github.com/banodoco/Steerable-Motion/tree/1b18a647f70528076156d6b9867d4684bab0e148/demo) · [License](https://github.com/banodoco/Steerable-Motion/blob/1b18a647f70528076156d6b9867d4684bab0e148/LICENSE.txt) · [Notices](https://github.com/banodoco/Steerable-Motion/blob/1b18a647f70528076156d6b9867d4684bab0e148/NOTICE)

Use the pinned downloads here for the original demos. Older links that follow `main` may lead to the Astrid version. To undo a failed recovery, stop ComfyUI and move the staged copy out of `custom_nodes` before restoring your backup.

## Rehearsal and publication checks

These checks belong to the migration plan. End the user-facing section above this heading.

- **EX-2** links the opening notice to the heading in the same README. The [original README](https://github.com/banodoco/Steerable-Motion/blob/1b18a647f70528076156d6b9867d4684bab0e148/README.md#L28-L37) has five AnimateDiff downloads that follow `main`. On the legacy documentation branch, use immutable demo links or branch-relative paths. Preserve the frozen commit unchanged. Link `legacy/comfyui`, the release tag, exact commit and verified demo paths from the successor. Ensure the old installation guidance cannot send readers back to the new default branch to install these nodes.
- **EX-6** rehearses a fresh install and recovery after a simulated update in disposable directories. Start from the opening notice. With the simulated default branch containing only the Astrid version, fetch each legacy link, check the expected contents and parse the workflow JSON. Compare the [registered keys](https://github.com/banodoco/Steerable-Motion/blob/1b18a647f70528076156d6b9867d4684bab0e148/SteerableMotion.py#L1055-L1073) with the exported node map on the legacy setup, check both demos resolve their Steerable Motion nodes and confirm the original backup is intact. Record missing third-party prerequisites separately. This proves node loading and workflow resolution. Rendering and ongoing support are outside this check.
- **Planning evidence.** At `1b18a647f70528076156d6b9867d4684bab0e148`, all five old AnimateDiff downloads and the Wan sample parsed as JSON. The AnimateDiff examples referenced `BatchCreativeInterpolation`, `RemoveAndInterpolateFrames` and `IpaConfiguration`. The Wan example referenced `VideoContinuationGenerator`, `WanInputFrameNumber` and `WanVideoBlender`. All six names appeared in the seven-entry registration map. This was static inspection only. No ComfyUI installation or runtime was changed.
