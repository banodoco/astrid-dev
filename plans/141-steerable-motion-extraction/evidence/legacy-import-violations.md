# Legacy import inventory

Lead ruling [R20](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7760370664) assigns the legacy private-import violations to an EX-2 follow-up. They are outside the staged EX-1 payload and do not prove installed compatibility. The EX-2 holder and its recovery draft remain intact; changing or removing legacy files requires owner-authorized cutover and writer handoff.

On the EX-1 pack candidate `f658c3944feb8bb94dc35371cb8b6a6900ea0d31`, using the donor `6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505` import contract with the pack manifest, a read-only full-checkout import scan found **64 violations** across these files:

| Path | Violations |
| --- | ---: |
| `SteerableMotion.py` | 6 |
| `imports/ComfyUI_Frame_Interpolation/import_vfi_utils.py` | 6 |
| `imports/ComfyUI_Frame_Interpolation/install.py` | 2 |
| `imports/ComfyUI_Frame_Interpolation/other_nodes.py` | 4 |
| `imports/ComfyUI_Frame_Interpolation/vfi_models/film/__init__.py` | 4 |
| `imports/ComfyUI_Frame_Interpolation/vfi_models/film/film_arch.py` | 16 |
| `imports/ComfyUI_IPAdapter_plus/CrossAttentionPatchImport.py` | 3 |
| `imports/ComfyUI_IPAdapter_plus/IPAdapterPlus.py` | 11 |
| `imports/ComfyUI_IPAdapter_plus/image_proj_models.py` | 4 |
| `imports/ComfyUI_IPAdapter_plus/utils.py` | 8 |

These are findings on the current full checkout, not a claim that legacy recovery is broken. [EX-1 extraction inventory](https://github.com/banodoco/Steerable-Motion/blob/f658c3944feb8bb94dc35371cb8b6a6900ea0d31/docs/extraction-inventory.md) records the worker's payload-only and full-checkout results. Re-run the full validator on the eventual exact candidate; do not infer installed compatibility from the payload-only result.
