# Project checks in Astrid Dev

[Documentation integrity](workflows/docs.yml) uses the Otto commit in the
merge's first-parent `otto.toml`. That version of Otto reads the base
[project CI policy](project-ci.toml) and the configured project root. A PR
that changes the pin, policy, workflow or any other non-project path gets
full CI. The first rollout also runs full CI when the old Otto lacks the
planner.

| Changes to existing project packs | Required proof |
| --- | --- |
| Task tables only | Compare task readiness for each changed folder and run the task tests |
| Plans or inputs, optionally with tasks | Add planning, delivery, record, catalog and public feed tests. Compare readiness for active projects |
| Additions, moves, deletions, modes, evidence, releases, code and other changes | All 24 unittest shards with exact census and verdict checks |

Project-specific tests in `[[by_project]]` follow the exact folder even for
task-only changes. For example, project 141 runs its real pack dispatch
test. Multi-project PRs run the union once. The full census checks that
every selector still names tests.

Both focused routes keep the workspace checks, validate refreshed generated
views in a separate checkout and send the proposed public feed through the
live Astrid App parser. Main can cache dependencies by the exact App tree
and toolchain. The [Otto installer](actions/setup-otto/action.yml) reuses
pip's built wheels for the same declaration, setup script and Python
environment. Cache hits still verify Otto's Git commit and run the App
parser. The required `documentation`
job checks the job results and candidate identity. The broader impact report
runs on full candidates and remains advisory.

## Reproduce a committed merge locally

```sh
bash env/otto-setup.sh
python3 -m otto.project_ci plan HEAD^1 HEAD
python3 -m otto.project_ci run --receipt /tmp/project-ci.json
```

The last command runs the selected unittest groups only. For a task edit
such as project 91, also compare readiness against a separate base checkout.

```sh
git worktree add --detach ../dev-ci-base HEAD^1
python3 scripts/ci_records_only.py compare ../dev-ci-base . 91-agent-main-green
git worktree remove ../dev-ci-base
```

Use `compare-projects` for a plan or inputs change. The normal workspace
and App jobs remain required. Every push to main requests the full suite.
If a full shard fails after a focused merge, Otto compares its failing test
IDs with the PR receipt for that base and tree. A missing receipt cannot
certify coverage. On an omission, set the Actions repository variable
`OTTO_PROJECT_CI=full` before the next merge and rerun all jobs. Correct
the selection and replay both routes before removing the override. Main
runs superseded by later pushes may be cancelled under the existing policy.
