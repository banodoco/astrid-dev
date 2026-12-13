Changed:
astrid/core/execution/persistent_supervisor.py — removed top-level `from runtime_protocol import platform`; the import now happens lazily in `_journal`, so importing the execution package no longer fails when Runtime is absent, and a missing `runtime_protocol` still surfaces at actual use.
astrid/core/gateway/__init__.py — `_configure_process_control` now catches `ModuleNotFoundError` only when `exc.name` is `runtime_protocol` or starts with `runtime_protocol.`, returns (best-effort strict, as `configure_process_control_from_install` documents), and re-raises anything else; doctor dispatch then reports the missing Runtime in its bundle. Note: the card lists `astrid/__init__.py`, but `_configure_process_control` lives in astrid/core/gateway/__init__.py:176; supervisor-lazy alone still escaped at platform_helpers.py:12 via that import (probed), so this file was required.
astrid/core/gateway/dispatch.py — no new change; attempt 1's guard retained as instructed.

Why: product-bug. Under `python -S`, importing the execution package (via gateway `_configure_process_control`) hit persistent_supervisor.py:17's top-level runtime import before doctor ran, so the error escaped to the gateway's unstructured handler instead of dispatch's doctor-unknown-shared bundle (runtime_unavailable, runtime-contact). The lazy import plus the exc.name-checked guard route it into that existing diagnostic branch.

Ids now passing:
tests/test_public_boundary.py::test_actual_cli_diagnostics_missing_runtime_protocol_stays_in_bundle

Still failing: none

Proof:
Reproduced first: bash scripts/worker-env/agent-pytest.sh -v -rA 'tests/test_public_boundary.py::test_actual_cli_diagnostics_missing_runtime_protocol_stays_in_bundle' — 1 failed (stderr unstructured ModuleNotFoundError at test_public_boundary.py:164).
After fix, same command — 1 passed.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/test_public_boundary.py tests/core/gateway/test_doctor_bundle.py — 110 passed.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/test_generic_host_persistent.py tests/test_cli_surface_conformance.py tests/test_gateway_diagnostics_i08.py — 50 passed.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/core/generation/test_dispatch_compatibility.py tests/core/generation/test_lazy_backend_imports.py — 8 passed.