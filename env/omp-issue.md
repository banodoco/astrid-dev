# Optional OMP issue extension hook

15 December 2026 · [Development commands](dev/README.md) · [Machine setup](../README.md)

An opt-in way to install and check the OMP issue extension from this checkout. It is
**not** part of [env/install.sh](install.sh) and changes no profile, so the default
machine setup and every existing profile are untouched. It performs machine setup only:
it never starts a session, claims a plan, posts a comment or stores a credential.

The extension and its private `OMP_ISSUE_*` contract stay owned by the issue-channel
checkout. This hook is a thin, profile-aware entry point that delegates to that
checkout's own idempotent `integrations/astrid/{install,doctor}.sh`, so there is no
second installer to keep in sync and no new protocol to review.

## Use

Use a trusted [Otto receiver checkout](https://github.com/banodoco/otto/tree/main/integrations/issue-channel).
The hook executes scripts from that directory. Keep that checkout available and
separate from the installed Otto version in this workspace.

```bash
repo=/absolute/path/to/otto/integrations/issue-channel
bash env/dev/omp-issue.sh install --repo "$repo" --profile claude --dry-run
bash env/dev/omp-issue.sh install --repo "$repo" --profile claude
bash env/dev/omp-issue.sh doctor  --repo "$repo" --profile claude --omp "$(command -v omp)"
```

- `--profile linux|claude|codex` mirrors [env/install.sh](install.sh). Only the label is
  forwarded; the extension targets whatever OMP is on `PATH` (17.4.0 or 19.6.1).
- `--dry-run` (install) prints the resolved paths and writes nothing, matching the
  installer's preview convention.
- `--omp BIN` (doctor) selects the executable to probe; `--json` adds a machine-readable
  summary line. The doctor is read-only.
- Isolate a rehearsal with `ASTRID_OMP_ISSUE_BIN` and `ASTRID_OMP_ISSUE_HOME`.

The installer writes one managed launcher (`omp-issue`) and one recorded extension path,
and is safe to re-run. Attaching to a board is a session step: a normalized
JSON receipt with `board` and `name` can be passed via `--claim`. The default
mode is off. Follow [the board launch example](https://github.com/banodoco/otto/tree/main/integrations/issue-channel#use-an-assigned-astrid-dev-board)
to set the trusted author, exact run, recipient session and persistent home.
A board wake leaves task assignment with the dispatcher.

## Test the hook

```bash
bash env/dev/test_omp_issue_hook.sh
```

Disposable temp directories, a stub checkout and a fake executable; no network, profile,
OMP state or real install is touched.
