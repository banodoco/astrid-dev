# Runtime focused-proof dispatch: review proposal

**Status:** proposal only; no repository workflow edits, product pushes, or CI dispatches. Basis: `astrid-runtime` final base `d4274c6be12eda6662d64c164490edc742fdda34`, 3 December 2026. Runtime candidate may be chosen by the existing `ref` input; Agent is a separate immutable peer. Owner/Lead must authorize any implementation and hosted execution under the applicable release rules.

## Findings and proposed behavior

- `.github/focused-proof.py` at the base validates selector syntax, reads `PROOF_SELECTORS` or the sole commit trailer, runs each selector separately, and fails when the pytest exit is nonzero or the JUnit report contains no non-skipped testcase. It has inline `--self-test` coverage for selectors and trailers; no separate focused-workflow test was found in the repository. Its pytest command omits `-m`, so Runtime `pyproject.toml` defaults (`not integration and not darwin_native and not live`) deselect integration cases even when the exact node ID is supplied.
- `.github/workflows/focused-proof.yml` accepts only `ref` and `selectors`; its `AGENT_OVERRIDE` is hardcoded empty, despite the existing full-SHA validation, Agent checkout and effective SHA summary. Pushes on `task/**` continue to use those same defaults. The selected Runtime checkout determines `tests/astrid-agent.pin`.
- `.github/workflows/nightly.yml` already has `agent_sha`, validates a full SHA and records both checkout SHAs; it runs the broad integration suite with `-m integration`, not per-selector focused proof. This proposal changes neither nightly behavior nor its spending/venue authority.
- Add optional boolean dispatch input `integration`, default false, and optional string `agent_sha`, default empty. Empty/false integration leaves the old command, addopts and trailer behavior unchanged on pushes and dispatches. True adds exactly `-m 'integration and not darwin_native and not live'` to each existing selector invocation: this explicit expression overrides pytest's default marker while retaining both exclusions. It is not a free-form marker expression and cannot request live or native-only tests. A mixed batch containing an unmarked or live-only selector still fails that selector's zero-executed guard; use separate dispatches for different modes.
- `agent_sha` is passed as an environment value, never interpolated into shell source. Empty selects the existing lock file. The existing full 40-hex validation remains; normalize case before `git fetch`/HEAD equality so an uppercase valid SHA is not incorrectly rejected. Fetch and detached checkout already fail if the commit is unavailable; the existing HEAD equality and summary prove effective peer identity. A valid but inaccessible/unreachable Agent SHA must fail rather than fall back to another revision. This does not modify the tracked pin. At dispatch, select a reachable Runtime ref and Agent SHA and record both exact source heads and run URL.
- The boolean/marker restriction reduces accidental selection of tests explicitly marked `live` or `darwin_native`; it does not prove that every integration test is offline or cost-free. No hosted run, cloud machine or spend is authorized by this proposal. Continue the separate no-spend and release admission rules.

## Proposed unified diff

Whitespace-only context lines are displayed without their leading space; restore that space before applying this illustrative patch.

```diff
--- a/.github/focused-proof.py
+++ b/.github/focused-proof.py
@@ -31,7 +31,17 @@
         raise ValueError('expected exactly one Proof: trailer')
     return values[0]

+def integration_mode(value):
+    """Accept only the workflow boolean, including an omitted push input."""
+    value = value.strip().lower()
+    if value in ('', 'false'):
+        return False
+    if value == 'true':
+        return True
+    raise ValueError('PROOF_INTEGRATION must be true or false')
+
 def run():
+    integration = integration_mode(os.environ.get('PROOF_INTEGRATION', ''))
     explicit = os.environ.get('PROOF_SELECTORS', '')
     message = subprocess.check_output(['git', 'show', '-s', '--format=%B', 'HEAD'], text=True)
     chosen = selectors(explicit if explicit.strip() else trailer(message))
@@ -41,7 +51,10 @@
     for index, selector in enumerate(chosen):
         report = reports / f'proof-{index + 1}.xml'
         if KIND == 'python':
-            command = [sys.executable, '-m', 'pytest', '-q', '-rA', selector, f'--junitxml={report}']
+            command = [sys.executable, '-m', 'pytest', '-q', '-rA']
+            if integration:
+                command += ['-m', 'integration and not darwin_native and not live']
+            command += [selector, f'--junitxml={report}']
             env = os.environ.copy()
         else:
             env = dict(os.environ, FOCUSED_PROOF_FILE=selector)
@@ -67,6 +80,13 @@
     def test_reject(self):
         for value in ('', '--help', '../tests/test_a.py', 'tests/../test_x.py', 'src/a.test.ts;touch', 'src/a.test.ts\n--help'):
             with self.subTest(value=value), self.assertRaises(ValueError): selectors(value)
+    def test_integration_mode(self):
+        for value in ('', 'false', 'FALSE'):
+            self.assertFalse(integration_mode(value))
+        self.assertTrue(integration_mode('true'))
+        for value in ('yes', 'true -m live', '1'):
+            with self.subTest(value=value), self.assertRaises(ValueError):
+                integration_mode(value)
     def test_trailer(self):
         self.assertEqual(trailer('Subject\n\nProof: one two\n'), 'one two')
         for message in ('Subject\n\nbody Proof: nope\n', 'Subject\n\nProof: a\nProof: b\n'):
--- a/.github/workflows/focused-proof.yml
+++ b/.github/workflows/focused-proof.yml
@@ -18,6 +18,15 @@
         description: "Space-separated test selectors; default is the head commit Proof trailer"
         required: false
         type: string
+      integration:
+        description: "Run integration-marked selectors (excludes live and darwin_native)"
+        required: false
+        default: false
+        type: boolean
+      agent_sha:
+        description: "Full Agent commit SHA; empty uses tests/astrid-agent.pin"
+        required: false
+        type: string
 permissions:
   contents: read
 jobs:
@@ -52,7 +61,7 @@
       - name: Select pinned Agent revision
         id: astrid-pin
         env:
-          AGENT_OVERRIDE: ""
+          AGENT_OVERRIDE: ${{ inputs.agent_sha }}
         shell: bash
         run: |
           sha="${AGENT_OVERRIDE:-$(cat tests/astrid-agent.pin)}"
@@ -60,6 +69,7 @@
             echo "Agent revision must be a full 40-character commit SHA" >&2
             exit 1
           fi
+          sha="${sha,,}"
           echo "sha=$sha" >> "$GITHUB_OUTPUT"
       - name: Checkout pinned Agent
         shell: bash
@@ -98,6 +108,7 @@
       - name: Run focused proof
         env:
           PROOF_SELECTORS: ${{ inputs.selectors }}
+          PROOF_INTEGRATION: ${{ inputs.integration }}
           REPORT_DIR: ${{ runner.temp }}/focused-proof
         run: python3 .github/focused-proof.py
       - name: Upload per-test reports
```

## Test and review plan

1. Run `.github/focused-proof.py --self-test` and a dedicated local test of the runner with a disposable Git repository, synthetic marked/unmarked tests and separate report directories. Verify default/push and omitted input run the same unmarked selector; explicit `integration=true` runs a marked selector; default selection of an integration test fails; true selection of an unmarked test fails; an integration+live case fails with zero executed. Keep assertions on the JUnit non-skipped testcase count and subprocess exit status; exercise malformed/missing XML and all-skipped reports using controlled mocks. Include an invalid boolean and an injection-shaped selector: fail before starting pytest.
2. Exercise `agent_sha` selection without network: blank uses `tests/astrid-agent.pin`; valid lowercase and uppercase 40-hex resolve to the same lower-case output; malformed, abbreviated, non-hex or injection-shaped input fails with no output. In a mocked/local Git remote, check a nonexistent 40-hex SHA, a non-commit object and a SHA unavailable in Agent all fail without fallback; verify the checked-out HEAD equals the selected peer and Runtime HEAD remains the requested ref. Check the step summary names both SHAs and no tracked pin changes.
3. Run `python -m py_compile .github/focused-proof.py`, parse YAML while preserving the literal `on` key, and run any repository workflow/schema checks available locally. Confirm existing push/trailer defaults and selector validation are unchanged, and no new permissions or arbitrary shell input are introduced. A unit test should also make a fixture with every collected case skipped, and another with no JUnit file, proving neither can become a green proof.
4. Only after separately authorized hosted execution, exercise one exact integration selector with a reachable exact Agent SHA and inspect both selected peer/Runtime summary and JUnit run id. Repeat a default-mode selection and an intentional no-selection failure; never count a no-selection result as proof. Do not trigger a hosted run as part of this proposal.

## Local verification performed

The proposal was applied only to scratch copies. Python compilation and the modified runner's self-tests passed (4 tests). A disposable local Git repository with synthetic tests confirmed default unmarked selection passes; default integration selection fails; explicit integration passes; explicit integration on an unmarked case fails; live+integration is excluded and fails for zero selection; malformed boolean and invalid selector fail. YAML parsed with PyYAML `BaseLoader`, and the extracted actual Agent-selection Bash block was executed locally: empty override selected the pin, uppercase valid 40-hex normalized, and short, non-hex and injection-shaped values failed. These checks exercised no hosted CI, network fetch, product workflow, or paid venue. Actual inaccessible-object checkout, exact-head action wiring, all-skipped/malformed-JUnit branches and installed product behavior remain test-plan items, not claimed proof.
