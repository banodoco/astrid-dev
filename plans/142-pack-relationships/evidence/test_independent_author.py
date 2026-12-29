"""Pin the PK-7 fresh-author trial: the recorded session, the raw logs and the record must agree.

The trial needs the installed product and a separate model session, so it is replayed by
``independent_author/run_trial.py`` (``prepare``, a fresh session, ``session``, ``finalize``) and its
outputs are committed beside this test. This test is stdlib-only. It re-reads the transcript, the
fresh session's own tool calls, the observer's raw log and the record, recomputes the claims that can be
recomputed from the raw log (installed host bytes against the host sources in this repository, installed
contribution bytes against the author's committed packs, what each host drew at each transition) and fails if
any of them stops holding.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRIAL = HERE / "independent_author"
TRANSCRIPT = TRIAL / "transcript.json"
SESSION = TRIAL / "author-session.json"
OBSERVER_LOG = TRIAL / "observer-log.jsonl"
HOSTS_SOURCE = TRIAL / "hosts"
AUTHOR_OUTPUT = TRIAL / "fresh_author_output"
RECORD = HERE / "independent-author.md"
HOSTS = ("caption_tool", "chart_tool")

STEPS = [
    ("fresh-session", "A separate model session, isolated from the evidence and the product source"),
    ("discover", "Read both hosts' palette contracts"),
    ("author", "What the fresh author wrote and installed"),
    ("public-interfaces", "Scan authored files, installed contribution bytes and the session's commands"),
    ("bad-api", "A deliberate unsupported API version, then recovery"),
    ("identical-keys", "One contribution key declared for two points"),
    ("absent-service", "A pack that needs a service that is not installed"),
    ("installed-hosts", "Installed host bytes against the host origin, at every transition"),
    ("lifecycle", "Every collection change, with the installed bytes and both hosts' rendered output"),
    ("installed-bytes", "Installed contribution bytes against the author's commits"),
    ("host-output", "What each host rendered from the installed declarations"),
    ("disable", "A contribution disabled in the project config, then enabled again"),
    ("update-rollback-removal", "Changed, restored and removed host output, with installed bytes"),
    ("host-draws-the-commit", "The caption host's drawn colours against the colours in the author's commits"),
    ("independent-rerender", "The harness reads the final installed collection from disk and renders it itself"),
]


def _harness():
    spec = importlib.util.spec_from_file_location("run_trial", TRIAL / "run_trial.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack_files(observation: dict, pack: str) -> dict[str, str]:
    prefix = pack + "/"
    return {name[len(prefix):]: digest for name, digest in observation["files"].items() if name.startswith(prefix)}


def colors(record: dict, host: str) -> list[str]:
    return record["observation"]["renders"][host]["receipt"]["inputs"]["colors"]


class IndependentAuthorTrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.transcript = json.loads(TRANSCRIPT.read_text(encoding="utf-8"))
        cls.steps = {step["step"]: step for step in cls.transcript["steps"]}
        cls.session = json.loads(SESSION.read_text(encoding="utf-8"))
        cls.log = [json.loads(line) for line in OBSERVER_LOG.read_text(encoding="utf-8").splitlines() if line.strip()]
        cls.observed = [r for r in cls.log if "observation" in r and not {"-h", "--help"} & set(r["argv"])]
        cls.record = RECORD.read_text(encoding="utf-8")
        cls.record_flat = re.sub(r"\s+", " ", cls.record.lower())

    # -------------------------------------------------------------- the session
    def test_transcript_covers_every_step_in_order_without_failure(self) -> None:
        self.assertEqual([(s["step"], s["title"]) for s in self.transcript["steps"]], STEPS)
        self.assertEqual(self.transcript["failures"], [], "the trial recorded a failing check")

    def test_the_transcript_pins_the_session_file_it_checked(self) -> None:
        self.assertEqual(self.transcript["session_digest"], "sha256:" + sha(SESSION))

    def test_the_author_was_a_separate_session_with_its_own_tool_calls(self) -> None:
        self.assertTrue(self.session["session_id"])
        self.assertNotEqual(self.session["agent"], "harness")
        self.assertIn("deepseek", self.session["model"].lower(), "the author model is part of the record")
        commands = [c["command"] for c in self.session["tool_calls"] if c.get("command")]
        self.assertGreaterEqual(len(commands), 40)
        self.assertEqual(self.steps["fresh-session"]["tool_calls"], len(self.session["tool_calls"]))
        prompt = self.session["prompt"]
        self.assertEqual(self.session["prompt_sha256"], hashlib.sha256(prompt.encode()).hexdigest())
        # The session's instructions are the ordinary request in brief.md, not the evidence or a script.
        brief = (TRIAL / "brief.md").read_text(encoding="utf-8").replace("{WORKSPACE}", "/tmp/fresh-author-ws")
        self.assertIn(brief.strip(), prompt)

    def test_the_session_never_touched_the_evidence_the_harness_or_the_product_source(self) -> None:
        forbidden = ("run_trial.py", "transcript.json", "independent-author.md", "test_independent_author",
                     "astrid-dev", "/tmp/pk7-agent", "/home/ec2-user/astrid", "/home/ec2-user/pk7",
                     "plans/142", "/observer")
        for call in self.session["tool_calls"]:
            for text in (call.get("command"), call.get("path")):
                for token in forbidden:
                    self.assertFalse(token in (text or ""), f"{call['tool']} touched {token!r}: {(text or '')[:120]}")

    def test_the_author_used_only_the_public_pack_command_for_astrid(self) -> None:
        for call in self.session["tool_calls"]:
            command = call.get("command") or ""
            self.assertNotRegex(command, r"astrid\.core\.(?!pack\.cli)|import astrid|from astrid")
        step = self.steps["public-interfaces"]
        self.assertEqual(step["violations"], {})
        self.assertEqual(step["commands_importing_astrid"], [])
        for path, modules in step["files_scanned"].items():
            for module in modules:
                self.assertFalse(module == "astrid.core" or module.startswith("astrid.core."), f"{path}: {module}")

    # -------------------------------------------------------------- the author's journey
    def test_discovery_publishes_both_point_contracts(self) -> None:
        for host in HOSTS:
            output = self.steps["discover"]["outputs"][host]
            self.assertIn(f"owner: {host}", output)
            self.assertIn("api: 1..2", output)
            self.assertIn("effects: none, read", output)
            self.assertIn("docs/packs/workflow-authoring.md#start-here", output)

    def test_bad_api_version_is_refused_by_astrid_then_the_pack_is_accepted(self) -> None:
        step = self.steps["bad-api"]
        refused = " ".join(step["refused"]["lines"])
        self.assertEqual(step["refused"]["exit"], 2)
        self.assertIn("api 7", refused)
        self.assertIn("supports 1..2", refused)
        self.assertIn("fix: set api to a supported version (1..2)", refused)
        self.assertIsNotNone(step["accepted_afterwards_by"])
        self.assertGreater(step["accepted_afterwards_at"], step["refused"]["n"])

    def test_identical_keys_are_diagnosed_with_both_paths_and_a_fix_then_clean(self) -> None:
        step = self.steps["identical-keys"]
        problem = step["problem"]
        self.assertEqual(problem["kind"], "repeated_key")
        self.assertIn("caption_tool.palette", problem["error"])
        self.assertIn("chart_tool.palette", problem["error"])
        self.assertIn("rename one contribution file", problem["fix"])
        self.assertIsNotNone(step["clean_afterwards"])

    def test_the_absent_service_is_refused_with_a_remedy_and_never_installed(self) -> None:
        step = self.steps["absent-service"]
        self.assertNotEqual(step["refused"]["exit"], 0)
        self.assertIn("Missing: colorsvc", step["refused"]["output"])
        self.assertIn("Install the dependency pack", step["refused"]["output"])
        installed = [p for p in step["installed_after"] if not p.startswith(".")]
        self.assertNotIn("colorsvc", installed)
        self.assertFalse([p for p in installed if p.endswith("lookup")])
        refused_adds = [r for r in self.log if r["argv"][:1] == ["add"] and r["exit"] != 0 and "Missing: colorsvc" in r["output"]]
        self.assertTrue(refused_adds, "add was never refused for the missing service")

    # -------------------------------------------------------------- installed bytes, recomputed from the raw log
    def test_installed_host_bytes_equal_the_host_sources_at_every_observed_transition(self) -> None:
        self.assertGreaterEqual(len(self.observed), 6)
        for host in HOSTS:
            source = {p.relative_to(HOSTS_SOURCE / host).as_posix(): sha(p)
                      for p in sorted((HOSTS_SOURCE / host).rglob("*")) if p.is_file()}
            self.assertTrue(source)
            # The repository ignores every SKILL.md: the harness writes it, and the installed copy must be that text.
            source["docs/SKILL.md"] = hashlib.sha256(_harness().host_skill(host).encode()).hexdigest()
            baseline = pack_files(self.observed[0]["observation"], host)
            for name, digest in source.items():
                self.assertEqual(baseline.get(name), digest, f"installed {host}/{name} differs from the committed host source")
            for record in self.observed:
                self.assertEqual(pack_files(record["observation"], host), baseline,
                                 f"{host} changed at {record['argv'][:1]} (call {record['n']})")

    def test_installed_contribution_bytes_equal_the_authors_committed_files(self) -> None:
        updates = [r for r in self.observed if r["argv"][:1] == ["update"] and r["exit"] == 0]
        self.assertTrue(updates)
        committed = {p.relative_to(AUTHOR_OUTPUT / "repo" / "packs" / "harbour_caption").as_posix(): sha(p)
                     for p in sorted((AUTHOR_OUTPUT / "repo" / "packs" / "harbour_caption").rglob("*")) if p.is_file()}
        installed = pack_files(updates[0]["observation"], "harbour_caption")
        for name, digest in committed.items():
            self.assertEqual(installed.get(name), digest, f"installed harbour_caption/{name} is not the committed file")

    def test_what_each_host_drew_follows_the_installed_declarations(self) -> None:
        by = {k: [r for r in self.observed if r["argv"][:1] == [k] and r["exit"] == 0]
              for k in ("add", "update", "rollback", "remove")}
        self.assertTrue(all(by.values()), {k: len(v) for k, v in by.items()})
        first_add, update, rollback, removal = by["add"][-1], by["update"][0], by["rollback"][0], by["remove"][0]
        rendered = lambda r, h: r["observation"]["renders"][h]  # noqa: E731
        self.assertNotEqual(rendered(first_add, "caption_tool")["digest"], rendered(first_add, "chart_tool")["digest"])
        self.assertTrue(colors(first_add, "caption_tool"))
        self.assertTrue(colors(first_add, "chart_tool"))
        self.assertNotEqual(colors(first_add, "caption_tool"), colors(update, "caption_tool"), "update did not change the host output")
        self.assertNotEqual(rendered(first_add, "caption_tool")["digest"], rendered(update, "caption_tool")["digest"])
        self.assertEqual(rendered(first_add, "caption_tool")["digest"], rendered(rollback, "caption_tool")["digest"],
                         "rollback did not restore the rendered image")
        self.assertEqual(pack_files(rollback["observation"], "harbour_caption"), pack_files(first_add["observation"], "harbour_caption"),
                         "rollback did not restore the installed bytes")
        self.assertEqual(colors(rollback, "chart_tool"), colors(first_add, "chart_tool"), "rollback touched the chart host")
        # removal: no file of the removed pack, the chart host draws nothing, the caption host is unchanged
        self.assertEqual(pack_files(removal["observation"], "harbour_chart"), {})
        self.assertEqual(colors(removal, "chart_tool"), [])
        self.assertEqual(rendered(removal, "caption_tool")["digest"], rendered(first_add, "caption_tool")["digest"])
        self.assertEqual(pack_files(removal["observation"], "harbour_caption"), pack_files(first_add["observation"], "harbour_caption"))

    def test_disabling_the_chart_contribution_changes_only_the_chart_host_and_is_reversible(self) -> None:
        step = self.steps["disable"]
        self.assertEqual(step["disabled_id"], "harbour_chart.harbour")
        off = {r["host"]: r for r in step["while_disabled"]}
        self.assertEqual(off["chart_tool"]["contributions"], [])
        self.assertEqual(off["caption_tool"]["contributions"], ["harbour_caption.harbour"])
        self.assertIn("harbour_chart.harbour", off["chart_tool"]["config"])
        self.assertEqual(step["before"][0]["digest"], step["after"][0]["digest"], "enabling it again did not restore the output")
        self.assertNotEqual(off["chart_tool"]["digest"], step["before"][0]["digest"])

    def test_the_host_drew_exactly_the_committed_colours(self) -> None:
        comparisons = self.steps["host-draws-the-commit"]["comparisons"]
        self.assertGreaterEqual(len(comparisons), 3)
        for comparison in comparisons:
            self.assertEqual(comparison["committed"], comparison["drawn"])
        self.assertNotEqual(comparisons[0]["committed"], comparisons[1]["committed"])
        self.assertEqual(comparisons[0]["committed"], comparisons[2]["committed"])

    def test_the_harness_rerendered_the_final_disk_state_itself(self) -> None:
        step = self.steps["independent-rerender"]
        last = self.observed[-1]["observation"]["renders"]
        for host in HOSTS:
            self.assertEqual(step["rendered"][host]["digest"], last[host]["digest"])
        self.assertEqual(step["packs_on_disk"], ["caption_tool", "chart_tool", "harbour_caption"])
        self.assertEqual(step["rendered"]["chart_tool"]["contributions"], [])

    # -------------------------------------------------------------- the record
    def test_the_record_names_the_transcript_digest(self) -> None:
        digest = sha(TRANSCRIPT)
        self.assertIn(f"sha256:{digest}", self.record)

    def test_the_record_names_the_pins_and_every_required_outcome(self) -> None:
        for pin in ("30037577815eeed2eafc40adaa2ad6bbe1a78cd6",
                    "b9cf378a0bb19cfc27d50a97aa685a404372847e",
                    "d9cdf4dd753df61619ce420feb77793715e5018b",
                    "f96b87bf6f685acba8b2874c79c24f6f80afb066",
                    self.session["session_id"], self.session["model"]):
            self.assertIn(pin, self.record, f"the record omits {pin}")
        for claim in ("a separate model session", "bad api version", "identical keys", "absent service", "disable",
                      "rollback", "installed host bytes", "removal", "no public command", "claims left",
                      "no authored or installed contribution file imports a private astrid.core module"):
            self.assertIn(claim, self.record_flat, f"the record omits {claim!r}")
        self.assertNotIn("no fresh human or model session ran", self.record_flat)
        self.assertRegex(self.record, r"^# PK-7\b", re.M)


if __name__ == "__main__":
    unittest.main()
