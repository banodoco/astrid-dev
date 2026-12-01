# Agent #713: what changed between opening and merge (1 December 2026)

Opened at `b0c63798d`; merged at `b408d7067` (release/16/main `55636b017`). Each change came from gating a full CI run by failing test id against a `release/16/main` base run (`gate.py`), under the lead's rule (new red by id blocks; inherited, Darwin-only and Windows-only reds do not).

| Head | Change | Why |
| --- | --- | --- |
| `790757bd2` | Revert I4 (ETA warm-up guard) | Turned `test_tasks_follow_reports_defensible_progress_speed_and_eta` red on a new id; dropped to Release 17, not repaired |
| `6996e63d8` | Moved two blocks of existing base code from `_child_environment` and `_run_task_impl` into `host_render_support.py` | The execution-size gate: a function over 200 lines may not grow. Chosen over the owner-acceptance list; gate violations=0; 0 changed outcomes over 3,540 tests (Luna worker EXT4, proof checked by the manager; the worker's run was cut off by a container restart and its start side was rerun) |
| `346c87109` | Restored the stdlib `os` in the win32-only `__import__("os")` and in the embedded `_STRICT_NETWORK_STARTUP` script | F17's `os` to `filesystem` rename had rewritten both; Windows failed to import `generic_host` on the PR, and passed on the base |
| `c2153828d` | Regenerated `cli-surface.json` and `artifacts.json` (I9); test fake accepts `**kwargs` (I16b); gateway falls back to a null context without pack-discovery dependencies (I19 wave) | 10 new Linux ids |
| `b408d7067` | Passed `paths` to `_validated_matching_owner_identity` in `scripts/pod_runtime_ready.py` and its test | Runtime ff1a4c2f made `paths` required; Agent/Runtime pin skew, 4 new ids |

Lessons: a mechanical rename must be checked inside string literals and platform branches (the by-id gate found it, the narrow runs did not); a Runtime pin bump needs a run of the Agent scripts that call Runtime private helpers; local runs on Linux cannot see Darwin or Windows reds, so the full CI run is the gate.
