"""Offline load and contention tests for the shared dispatcher state directory."""
import base64
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tempfile
from threading import Barrier, Event
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import task_dispatch as d
import authority_fixture
import test_ember_runner
from test_lane_briefs import brief


class DispatchLoadTests(unittest.TestCase):
    def setUp(self):
        self.live = authority_fixture.install(self, None)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plans, self.boards, self.specs = {}, {}, {}
        self.review = set()
        self.state = self.root / "state"
        self.stub(d, "ROOT", self.root)
        self.stub(d, "load_workspace", lambda *a, **kw: SimpleNamespace(root=self.root))
        # These fixtures have no plan folders; landing and read-only rows are covered in test_task_dispatch.
        self.stub(d, "landing_card", lambda *a: False)
        self.stub(d, "pushes_nothing_card", lambda *a: False)
        self.stub(d, "current", lambda: None)
        self.stub(d, "free_window", lambda timeout: None)
        self.stub(d, "remote_base", lambda *a: "a" * 40)
        self.stub(d, "acknowledge", lambda *a: None)
        self.stub(d, "claim", self.claim)
        self.stub(d.shutil, "which", lambda name: name)
        self.stub(d, "command", self.models)
        self.stub(d, "rest", self.read_brief)
        self.stub(d.runner, "load_card_spec", lambda root, plan, card, **kw: self.specs[plan, card])
        self.stub(d.runner, "run_card", self.work)
        self.stub(d.dev, "_dev_context", lambda ws, args: self.plans[int(args.plan)])
        self.stub(d.dev, "_dev_board", lambda ctx: dict(number=ctx.number, run=ctx.run_id))
        self.stub(d.dev, "_dev_board_run", lambda workspace, board: board["run"])
        self.stub(d.dev, "_dev_holder_reservations", self.reservations)
        self.stub(d.dev, "_dev_holder_chain", lambda *a: [])
        self.stub(d.dev, "_dev_open_reservation", lambda ctx, board, card:
                  self.boards[ctx.number].get(card, {}).get("holder"))
        self.stub(d.dev, "_dev_plan_holders", lambda ws, n, now, **options:
                  (self.plans[n], [s.copy() for s in self.boards[n].values()]))
        self.stub(d.dev, "_dev_progress_holder", lambda *a: None)
        self.stub(d.dev, "_dev_task_ready_run", self.ready)

    def stub(self, module, name, value):
        p = patch.object(module, name, value)
        p.start()
        self.addCleanup(p.stop)

    def read_brief(self, endpoint):
        prefix = f"repos/{d.runner.RECORDS_PROOF_REPO}/contents/"
        self.assertTrue(endpoint.startswith(prefix) and endpoint.endswith("?ref=main"))
        path = self.root / endpoint.removeprefix(prefix).removesuffix("?ref=main")
        return {"content": base64.b64encode(path.read_bytes()).decode()}

    def models(self, *args):
        self.assertEqual(args, ("codex", "debug", "models"))
        return json.dumps({"models": [{"slug": "gpt-6-astra", "supported_reasoning_levels":
                                      [{"effort": "high"}, {"effort": "xhigh"}]}]})

    def ready(self, ws, args):
        # Exercise Otto's lane-wide scheduling with synthetic per-plan readiness.
        if getattr(args, "lane", None):
            return d.dev._dev_task_holder_lines(ws, args)
        number = int(args.plan)
        lines = [f"READY {r.task_id}" for r in self.plans[number].rows]
        if number in self.review:
            lines.append("REVIEW RS1 due")
        return lines

    def lane(self, name, routes, *, cap=4, starts=4, paths=None):
        path = Path(f"releases/16/briefs/{name}.md")
        text = brief(lane=name, state="running", go="granted",
                     rows=[(f"{n}-demo", "16") for n in routes]).replace(
            "## Roles", f"## Roles\n\n- **Dispatcher:** `deploy`. Plans: {', '.join(map(str, routes))}. "
            f"At most {cap} open writers and {starts} new starts.\n- **Ember:** on\n"
            "- **Programmatic dispatch:** on")
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / "releases/16.md").touch()
        (self.root / path).write_text(text)
        cards = {}
        template = test_ember_runner.EmberRunnerTests()._spec()
        for n, kinds in routes.items():
            self.boards[n] = {}
            rows = []
            self.plans[n] = SimpleNamespace(number=n, rows=rows, release=16, lane_path=path,
                                            workspace=SimpleNamespace(root=self.root), run_id=f"r16-{name}",
                                            fields={"Status": "active"}, lane_text=text,
                                            lane=dict(lane=name, state="running"))
            for i, route in enumerate(kinds):
                card = f"C-{i}"
                rows.append(SimpleNamespace(task_id=card, route=route, outcome="", scope="", depends_on="—"))
                self.specs[str(n), card] = replace(template, lane=name, plan=str(n), card=card,
                                                   route=route, board_number=n, run_id=self.plans[n].run_id,
                                                   board_url=f"https://github.com/{template.repo}/issues/{n}",
                                                   brief_path=path.as_posix())
                key = f"{n}/{card}"
                cards[key] = dict(repo=template.repo, paths=[(paths or {}).get(key, key)], claims_left="none",
                                 whole_repo=True)
        permit = self.root / f"{name}.permit"
        permit.write_text(json.dumps(dict(cards=cards, session="deploy", activation="approved",
                                          brief_sha256=hashlib.sha256(text.encode()).hexdigest(),
                                          expires="2099-01-01T00:00:00Z", astra="gpt-6-astra")))
        return SimpleNamespace(plan=None, lane=name, state_dir=self.state, execute=permit,
                               base_dir=self.root, limit=4, muse_cli_login=True)

    def reservations(self, ctx, board, card, holder):
        row = self.boards[board["number"]].get(card)
        if not row or row["holder"] != holder:
            return []
        return [({"id": row["ref"]}, None)]

    def claim(self, jobs, session, state):
        for job in jobs:
            s = job.spec
            board = self.boards[int(s.plan)]
            self.assertNotIn(s.card, board)
            ref = int(s.plan) * 1000 + len(board) + 1
            board[s.card] = dict(card=s.card, holder=job.holder, state="active", ref=ref,
                                 chat=None, base=None, deliver=None, resume=None)
            if job.generation:
                d.check_attempt_board(state, job, *d.check_holder(job), bind=True,
                                      posted=f"{s.board_url}#issuecomment-{ref}")
        return "progress"

    def work(self, *, plan, card, on_start, **kw):
        on_start("a" * 40)
        self.boards[int(plan)][card]["state"] = "proof"
        return dict(status="READY-PROOF")

    def test_managed_passes_partition_one_permit_and_keep_review_separate(self):
        args = self.lane("managed", {101: "NXS"})
        permit = json.loads(args.execute.read_text())
        path = self.root / "releases/16/briefs/managed.md"
        text = path.read_text().replace("- **Ember:** on", "- **Managed profile:** modal-v1")
        path.write_text(text)
        self.plans[101].lane_text = text
        permit["brief_sha256"] = hashlib.sha256(text.encode()).hexdigest()
        with self.assertRaisesRegex(ValueError, "requires a modal-v1 permit"):
            d.queue(args, permit)
        self.assertIn("DeepSeek", d.queue(args)["preview"]["handoffs"][0]["next_action"])
        del permit["astra"]
        permit.update(managed_profile="modal-v1", deepseek_ceiling=50)
        args.execute.write_text(json.dumps(permit))
        self.stub(d, "ember_route", lambda *a: self.fail("unexpected Ember fallback"))
        self.stub(d.shutil, "which", lambda n: n if n == "omp" else None)
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "fixture"}):
            ordinary = d.tick(args)
            self.assertEqual(ordinary["review"], dict(transport="native", model="aws/us.openai.gpt-6.3-astra",
                                                       effort="high", independent=True, launch=False))
            author, = ordinary["results"]
            self.assertEqual((author["card"], author["model"], author["provider"], author["transport"]),
                             ("C-0", "deepseek-ai/DeepSeek-V4.1-1216", "deepseek-flash", "cli"))
            (args.state_dir / d.DEEPSEEK_LEDGER).write_text('{"attempts": {}}')
            args.native_parent = True
            d.announce_consumer(self.state, "supervisor", lane="managed", model=d.ANY_MODEL)
            parent = d.tick(args)
            self.assertEqual([(r["card"], r["model"], r["effort"], r["transport"])
                              for r in parent["results"]],
                             [("C-1", "aws/us.anthropic.claude-sonnet-5-5", "default", "native"),
                              ("C-2", "gcp-native/gemini-4-neon", "high", "native")])

    def test_provider_400_quarantines_the_route_and_repeats_stop_one_card_not_the_lane(self):
        """What a real runner result carries (`error_class`, a sanitized label) is what the breaker acts on."""
        args = self.lane("breaker", {101: "NN", 102: "N"})
        args.limit = 1
        started = []
        outcome = {}

        def failing(*, plan, card, on_start, **kw):
            on_start("a" * 40)
            started.append(f"{plan}/{card}")
            return dict(status="BLOCKED", **outcome)

        self.stub(d.runner, "run_card", failing)
        # A GitHub 400 in the reason, with no provider class: the model route is not quarantined.
        outcome.update(reason="records proof failed (gh api exited 1: HTTP 400 Bad Request)")
        github = d.tick(args)
        self.assertEqual([r["status"] for r in github["results"]], ["BLOCKED"])
        self.assertEqual(d.dispatch_breaker.snapshot(self.state)["routes"], {})
        # The provider's own 400, as the runner types it.
        outcome.clear()
        outcome.update(reason="muse exec failed (exit 1, steps=0)", error_class=d.runner.PROVIDER_400)
        first = d.tick(args)
        route = f"{first['results'][0]['provider']}/{first['results'][0]['model']}"
        self.assertEqual(first["results"][0]["error_class"], d.runner.PROVIDER_400)
        self.assertEqual(list(d.dispatch_breaker.snapshot(self.state)["routes"]), [route])
        count = len(started)
        second = d.tick(args)
        self.assertEqual(second.get("results", []), [])
        self.assertTrue(second["skipped"])
        self.assertTrue(all("quarantined after a deterministic provider 400" in s["reason"] for s in second["skipped"]))
        self.assertEqual(len(started), count)
        self.assertTrue(d.dispatch_breaker.clear(self.state, route))
        self.assertGreater(len(d.tick(args).get("results", [])), 0)

    def test_the_same_failure_twice_stops_that_card_while_another_route_and_card_progress(self):
        args = self.lane("repeat", {101: "N", 102: "N"})
        args.limit = 4
        outcomes = {}

        def worker(*, plan, card, on_start, **kw):
            on_start("a" * 40)
            return outcomes[f"{plan}/{card}"]

        self.stub(d.runner, "run_card", worker)
        stuck = dict(status="BLOCKED", reason="muse exec failed (exit 1, steps=0)")
        outcomes.update({"101/C-0": stuck, "102/C-0": dict(status="READY-PROOF")})
        d.dispatch_breaker.observe(self.state, "101/C-0", "any/route", "BLOCKED", stuck["reason"])
        d.tick(args)  # The pass's own attempt is the second identical failure.
        self.assertIn("101/C-0", d.dispatch_breaker.snapshot(self.state)["cards"])
        self.assertEqual(d.dispatch_breaker.snapshot(self.state)["cards"]["101/C-0"]["count"], 2)
        with self.assertRaises(d.dispatch_breaker.Tripped):
            d.dispatch_breaker.check(self.state, "101/C-0", "any/route")
        d.dispatch_breaker.check(self.state, "102/C-0", "any/route")
        self.assertEqual(d.dispatch_breaker.snapshot(self.state)["routes"], {})

    def test_native_parent_and_timer_partition_one_permit_without_cli_fallback(self):
        args = self.lane("mixed", {101: "NXS"})
        permit = json.loads(args.execute.read_text())
        permit["astra_transport"] = "native"
        args.execute.write_text(json.dumps(permit))
        self.stub(d, "command", lambda *a: self.fail("unexpected CLI model lookup"))
        self.stub(d.shutil, "which", lambda n: n if n == "muse" else None)
        normal = d.tick(args)
        self.assertEqual([r["card"] for r in normal["results"]], ["C-0"])
        args.native_astra = "gpt-6.3-astra"
        refused = d.tick(args)["skipped"]
        self.assertEqual([s["task"] for s in refused], ["101/C-1", "101/C-2"])
        self.assertIn("native handoff requires an approved matching Astra model and transport", [s["reason"] for s in refused])
        self.assertEqual(len(self.boards[101]), 1)
        args.native_astra = permit["astra"]
        d.announce_consumer(self.state, "supervisor", lane="mixed", model=d.ANY_MODEL)
        native = d.tick(args)
        self.assertEqual([(r["card"], r["effort"], r["transport"]) for r in native["results"]],
                         [("C-1", "high", "native"), ("C-2", "xhigh", "native")])

    def test_routes_send_x_to_the_cli_and_s_to_the_parent_without_astra(self):
        args = self.lane("cloud", {102: "NXS"})
        config = self.root / "codex-x.toml"
        config.write_text('model_provider = "example"\n[model_providers.example]\n'
                          'base_url = "http://127.0.0.1:9/v1"\nenv_key = "EXAMPLE_PROVIDER_KEY"\n')
        config.chmod(0o600)
        permit = json.loads(args.execute.read_text())
        del permit["astra"]
        permit["routes"] = {"X": {"transport": "cli", "model": "example-x-model", "effort": "high",
                                  "codex_config": str(config), "key_env": "EXAMPLE_PROVIDER_KEY"},
                            "S": {"transport": "native", "model": "example-s-model", "effort": "max"}}
        args.execute.write_text(json.dumps(permit))
        self.stub(d, "command", lambda *a: self.fail("unexpected CLI model lookup"))
        self.stub(d.os, "environ", dict(d.os.environ, EXAMPLE_PROVIDER_KEY="sentinel"))
        normal = d.tick(args)
        self.assertEqual([(r["card"], r["model"], r["transport"], r["provider"]) for r in normal["results"]],
                         [("C-0", d.runner.DEFAULT_MODEL, "cli", "muse"),
                          ("C-1", "example-x-model", "cli", "codex")])
        args.native_astra = "gpt-6-astra"
        self.assertEqual(d.tick(args)["candidates"], [])
        del args.native_astra
        args.native_parent = True
        d.announce_consumer(self.state, "supervisor", lane="cloud", model=d.ANY_MODEL)
        parent = d.tick(args)
        self.assertEqual([(r["card"], r["model"], r["effort"], r["transport"], r["provider"])
                          for r in parent["results"]], [("C-2", "example-s-model", "max", "native", "parent")])
        self.assertEqual(d.tick(args)["candidates"], [])

    def test_shared_astra_transport_can_differ_per_route(self):
        args = self.lane("split", {103: "NXS"})
        permit = json.loads(args.execute.read_text())
        permit["astra_transport"] = {"X": "cli", "S": "native"}
        args.execute.write_text(json.dumps(permit))
        normal = d.tick(args)
        self.assertEqual([(r["card"], r["transport"]) for r in normal["results"]], [("C-0", "cli"), ("C-1", "cli")])
        args.native_astra = permit["astra"]
        d.announce_consumer(self.state, "supervisor", lane="split", model=d.ANY_MODEL)
        self.assertEqual([(r["card"], r["effort"], r["transport"]) for r in d.tick(args)["results"]],
                         [("C-2", "xhigh", "native")])

    def test_one_two_and_many_plans_drain_in_bounded_mixed_batches(self):
        for plans, routes in (([10], "NXNS"), ([11, 12], "NX"), (range(20, 52), "NX")):
            with self.subTest(count=len(plans)):
                # Reuse card names in every plan. Each pass should fill all four slots.
                args = self.lane(f"lane-{len(plans)}", dict.fromkeys(plans, routes))
                expected = [(str(n), f"C-{i}") for n in plans for i in range(len(routes))]
                for offset in range(0, len(expected), 4):
                    results = d.tick(args)["results"]
                    self.assertEqual([(r["plan"], r["card"]) for r in results], expected[offset:offset + 4])
                    self.assertEqual({r["status"] for r in results}, {"READY-PROOF"})
                    self.assertEqual({r["model"] for r in results}, {d.runner.DEFAULT_MODEL, "gpt-6-astra"})
                self.assertEqual(d.tick(args)["candidates"], [])
        self.assertEqual(len(d.receipts(self.state)), 72)

    def test_state_root_skips_a_runners_own_artifacts(self):
        """A runner's own files in a shared state root — its `*.events.json` stream and a
        `launch-*.json` launcher — are not dispatcher records: a pass reads its receipts beside
        them instead of dying on the first file it cannot parse."""
        self.state.mkdir(parents=True, exist_ok=True)
        (self.state / "x-1.events.json").write_text('{"type":"start"}\n{"type":"end"}\n')
        (self.state / "launch-x-1.json").write_text("#!/bin/sh\nomp run --prompt-file p\n")
        receipt = dict(holder="x-1", status="RUNNING", plan="1", card="A")
        (self.state / "x-1.json").write_text(json.dumps(receipt))
        self.assertEqual(d.receipts(self.state), [receipt])
        self.assertEqual(list(d.state_json(self.state)), [receipt])

    def test_state_root_still_raises_on_an_unreadable_receipt(self):
        """The skip is for a runner's artifacts alone: a record the dispatcher wrote and cannot read
        still raises, so a receipt is never silently dropped."""
        self.state.mkdir(parents=True, exist_ok=True)
        (self.state / "x-1.json").write_text("{not json")
        with self.assertRaises(json.JSONDecodeError):
            d.receipts(self.state)

    def test_scheduled_native_pickup_after_admission_collision(self):
        """One timer call must get from a busy lock to a real relay reply without a second wake."""
        args = self.lane("motion", {142: "X"})
        args.native_parent = args.queue_admission = True
        args.limit = 1
        args.native_relay_agent = "motion-relay"
        args.native_relay_wrapper = self.root / "fixture author.sh"
        args.native_relay_wrapper.write_text(
            'set -eu\n'
            'test "$PWD" = "$3"\n'
            'test "$(cat "$2")" = "offline prompt"\n'
            'echo "$1 $4" >> starts\n'
            'echo "offline reply" > "$5"\n')
        permit = json.loads(args.execute.read_text())
        permit.pop("astra")
        permit["routes"] = {"X": dict(transport="native", model="fixture-x", effort="high")}
        args.execute.write_text(json.dumps(permit))
        self.state.mkdir()
        d.announce_consumer(self.state, args.native_relay_agent, lane=args.lane, model="fixture-x")

        # The real relay runs outside the parent's patches. Only serve the live
        # brief read, so this test never reaches the host's GitHub client.
        endpoint = f"repos/{d.runner.RECORDS_PROOF_REPO}/contents/{self.plans[142].lane_path}?ref=main"
        gh = self.root / "gh"
        gh.write_text(f"""#!/bin/sh
set -eu
test "$*" = 'api {endpoint}'
echo '{json.dumps(self.read_brief(endpoint))}'
""")
        gh.chmod(0o700)
        self.enterContext(patch.dict(os.environ, PATH=f"{self.root}{os.pathsep}{os.environ['PATH']}"))

        def worker(*, native_handoff, on_start, plan, card, **kwargs):
            on_start("a" * 40)
            prompt = self.root / "prompt.txt"
            prompt.write_text("offline prompt")
            # The relay is a fresh Python process. Give it the same disposable board
            # as the producer so the real generation check never reaches GitHub.
            snapshot = self.root / "motion-board.json"
            snapshot.write_text(json.dumps(self.boards[142]))
            launcher = self.root / "load-relay.py"
            launcher.write_text(
                "import sys\n"
                f"sys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\n"
                "from test_dispatch_load import run_motion_relay\n"
                f"raise SystemExit(run_motion_relay({str(snapshot)!r}))\n")
            with patch.object(d, "__file__", str(launcher)):
                reply = native_handoff(prompt, self.root, time.monotonic() + 15)
            self.assertEqual(reply.strip(), "offline reply")
            self.boards[int(plan)][card]["state"] = "proof"
            return dict(status="READY-PROOF")

        self.stub(d, "acknowledge", lambda *a: "reservation")
        self.stub(d.runner, "run_card", worker)
        # Reproduce the 20:16 collision, then let the previous pass finish. The worker is
        # a local shell fixture whose whole lifetime is within this test.
        with patch.object(d.modal, "seccomp_mode", return_value=0):
            with ThreadPoolExecutor(max_workers=1) as pool:
                with (self.state / "admission.lock").open("a") as busy:
                    fcntl.flock(busy, fcntl.LOCK_EX)
                    result = pool.submit(d.tick, args)
                    deadline = time.monotonic() + 5
                    while not d.admission_queue(self.state) and time.monotonic() < deadline:
                        if result.done():
                            self.fail(f"pass did not wait: {result.result()}")
                        time.sleep(0.01)
                    queued, = d.admission_queue(self.state)
                    self.assertEqual(queued["transport"], "parent")
                    self.assertFalse(self.boards[142])
                report = result.result(timeout=30)
        delivered, = report["results"]
        self.assertEqual(delivered["status"], "READY-PROOF", report)
        self.assertEqual((self.root / "starts").read_text().splitlines(),
                         ["fixture-x " + delivered["holder"]])
        self.assertFalse(d.waiting_native(d.receipts(self.state)))

    def test_eight_lane_bursts_drain_without_duplicate_claims(self):
        lanes = [self.lane(f"lane-{i}", dict.fromkeys(range(10 + i * 8, 18 + i * 8), "NX"))
                 for i in range(8)]

        # Exercise the production queue. Submit each lane once per round and never retry in
        # the test. Holding the lock until every caller arrives forces actual contention.
        self.state.mkdir()
        self.stub(d, "ADMISSION_POLL", 0.01)
        for args in lanes:
            args.queue_admission = True
        with ThreadPoolExecutor(max_workers=8) as pool:
            for _ in range(4):  # 16 cards per lane, four starts per pass.
                with (self.state / "admission.lock").open("a") as busy:
                    fcntl.flock(busy, fcntl.LOCK_EX)
                    passes = [pool.submit(d.tick, args) for args in lanes]
                    deadline = time.monotonic() + 10
                    while len(d.admission_queue(self.state)) < len(lanes) and time.monotonic() < deadline:
                        time.sleep(0.01)
                    self.assertEqual(len(d.admission_queue(self.state)), len(lanes))
                for turn in passes:
                    report = turn.result(timeout=30)
                    self.assertEqual([r["status"] for r in report["results"]], ["READY-PROOF"] * 4)
                self.assertEqual(d.admission_queue(self.state), [])
        receipts = d.receipts(self.state)
        self.assertEqual(len(receipts), 128)
        self.assertEqual({(r["plan"], r["card"]) for r in receipts}, set(self.specs))

    def test_review_in_first_plan_leaves_only_start_for_sibling(self):
        args = self.lane("review", {10: "X", 11: "S"}, starts=1)
        self.review.add(10)
        report = d.tick(args)
        self.assertNotIn("preview", report)
        self.assertIn("REVIEW [10] RS1 due", report["attention"])
        self.assertEqual([r["plan"] for r in report.get("results", [])], ["11"], report)

    def test_promote_one_repair_without_bypassing_review_or_persisting_priority(self):
        args = self.lane("repair", {10: "X", 11: "XS"}, starts=1)
        p = json.loads(args.execute.read_text())
        p["first"] = "11/C-1"
        args.execute.write_text(json.dumps(p))
        self.review.add(11)
        self.assertEqual(d.queue(args, p)["candidates"], [("10", "C-0", "START")])
        self.review.clear()
        self.assertEqual(d.tick(args)["results"][0]["plan"], "11")
        self.assertIn("C-1", self.boards[11])
        self.assertEqual(d.tick(args)["results"][0]["plan"], "10")
        p["first"] = "11/unknown"
        with self.assertRaisesRegex(ValueError, "permitted card"):
            d.queue(args, p)

    def test_stale_explicit_pin_is_not_replaced_by_latest(self):
        args = self.lane("pinned", {10: "X"})
        p = json.loads(args.execute.read_text())
        p["cards"]["10/C-0"]["base_sha"] = "b" * 40
        args.execute.write_text(json.dumps(p))
        report = d.tick(args)
        self.assertIn("base_sha is stale", report["skipped"][0]["reason"])
        self.assertEqual(report["holds"], [])
        self.assertFalse(self.boards[10])

    def test_stale_priority_pin_leaves_start_for_ready_sibling_on_same_snapshot(self):
        args = self.lane("backfill", {10: "X", 11: "S"}, starts=1)
        p = json.loads(args.execute.read_text())
        p["first"] = "11/C-0"
        p["cards"][p["first"]]["base_sha"] = "b" * 40
        args.execute.write_text(json.dumps(p))
        with patch.object(d.dev, "_dev_plan_holders", wraps=d.dev._dev_plan_holders) as holders:
            report = d.tick(args)
        self.assertEqual(holders.call_count, 2)
        self.assertEqual(report["skipped"], [dict(task="11/C-0", reason="approved base_sha is stale, verify the new tip before updating the permit")])
        self.assertEqual(report["holds"], [])
        self.assertFalse(self.boards[11])
        self.assertEqual([r["plan"] for r in report["results"]], ["10"])

    def test_ember_cap_includes_sibling_receipt_before_board_catches_up(self):
        args = self.lane("ember", {10: "N", 11: "NNX"})
        path = self.root / self.plans[10].lane_path
        text = path.read_text().replace("**Ember:** on", "**Ember:** on, at most 2 workers")
        path.write_text(text)
        permit = json.loads(args.execute.read_text())
        job = d.prepare("10/C-0", "EMBER", permit, args)
        d.record(self.state, job, "RUNNING")
        args.lane, args.plan = None, 11
        for visible in (False, True):
            with self.subTest(visible=visible):
                if visible:
                    self.claim([job], "deploy", self.state)
                self.assertEqual(d.queue(args, permit)["candidates"],
                                 [("11", "C-0", "EMBER"), ("11", "C-2", "START")])

    def test_account_full_in_other_lanes_leaves_only_ember(self):
        for n in (10, 11):
            args = self.lane(f"lane-{n}", {n: "X"})
            job = d.prepare(f"{n}/C-0", "START", json.loads(args.execute.read_text()), args)
            d.record(self.state, job, "RECONCILE")
            if n == 11:
                self.claim([job], "deploy", self.state)
        (self.root / "releases/16.md").write_text("## Lanes\n\n- **ChatGPT account:** at most 2 open writers\n")
        report = d.tick(self.lane("third", {12: "XNS"}))
        self.assertEqual([(r["card"], r["model"]) for r in report["results"]], [("C-1", d.runner.DEFAULT_MODEL)])

    def test_first_look_is_local_and_distinguishes_configuration_from_activity(self):
        args = self.lane("demo", {10: "X", 11: "N"})
        with patch.object(d.dev, "_dev_task_ready_lines", side_effect=AssertionError):
            info = d.inspect_scope(args)
            self.assertEqual(info["mode"], "programmatic")
            self.assertEqual(info["dispatcher"], "deploy")
            self.assertEqual(info["dispatcher_plans"], [10, 11])
            # Legacy keys carry the same values until external readers move.
            self.assertEqual(info["deployer"], info["dispatcher"])
            self.assertEqual(info["deployer_plans"], info["dispatcher_plans"])
            self.assertIsNone(info["last_local_pass"])
            self.assertIn("not verified", info["scheduler"])
            self.assertFalse(self.state.exists())
        self.assertEqual(d.dispatch_mode("## Roles\n", None), "plan managers")
        stray = "## Roles\n\n## Notes\n- **Programmatic dispatch:** on"
        self.assertEqual(d.dispatch_mode(stray, {"session": "agent"}), "chat dispatcher")

    def test_release_pause_overrides_running_go_for_lane_and_plan(self):
        args = self.lane("demo", {10: "N"})
        release = self.root / "releases/16.md"
        release.write_text("# Release 16\n\n**Paused:** by owner\n## Rulings\n")
        with patch.object(d.dev, "_dev_task_ready_run", side_effect=AssertionError):
            for args.lane, args.plan in (("demo", None), (None, 10)):
                self.assertIn("Release 16 paused", d.inspect_scope(args)["next_action"])
                for report in (d.queue(args), d.tick(args)):
                    self.assertIn("Release 16 paused", report["holds"][0])
                    self.assertEqual(report["candidates"], [])
                    self.assertNotIn("session", report)
        release.write_text("## Rulings\n**Paused:** historical note\n")
        self.assertTrue(d.queue(args)["candidates"])

    def test_old_deployer_line_still_dispatches(self):
        # A brief written before the rename keeps the Deployer label; it still reads.
        args = self.lane("legacy", {10: "N"})
        path = self.root / self.plans[10].lane_path
        path.write_text(path.read_text(encoding="utf-8").replace(
            "- **Dispatcher:**", "- **Deployer:**", 1), encoding="utf-8")
        info = d.inspect_scope(args)
        self.assertEqual(info["mode"], "programmatic")
        self.assertEqual(info["dispatcher_plans"], [10])
        self.assertEqual(info["deployer_plans"], [10])

    def test_preview_identifies_next_operator_without_claiming_or_checking_permits(self):
        args = self.lane("preview", {10: "X", 11: "NXS"})
        self.review.add(10)
        args.execute = None
        report = d.tick(args)
        self.assertIn("ADMIT START [11] C-2", report["lines"])
        preview = report["preview"]
        self.assertEqual(preview["workers_started"], 0)
        self.assertEqual(preview["permit"], "not checked")
        ember, high, extra = preview["handoffs"]
        self.assertEqual([(h["task"], h["route"]) for h in (ember, high, extra)],
                         [("11/C-0", "N"), ("11/C-1", "X"), ("11/C-2", "S")])
        self.assertIn("Ember", ember["next_action"])
        self.assertNotIn("--native-astra", ember["next_action"])
        for handoff in (high, extra):
            self.assertIn("parent", handoff["next_action"])
            self.assertIn("--native-astra", handoff["next_action"])
        args.native_astra = "gpt-6-astra"
        self.assertEqual(d.tick(args)["preview"]["handoffs"], [high, extra])
        self.assertFalse(self.state.exists())
        self.assertFalse(any(self.boards.values()))

    def test_preview_does_not_mistake_an_n_start_for_astra_when_ember_is_off(self):
        args = self.lane("off", {10: "N"})
        path = self.root / self.plans[10].lane_path
        path.write_text(path.read_text().replace("- **Ember:** on", ""))
        args.execute = None
        report = d.tick(args)
        self.assertIn("ADMIT START [10] C-0", report["lines"])
        handoff, = report["preview"]["handoffs"]
        self.assertEqual(handoff["route"], "N")
        self.assertIn("reconcile", handoff["next_action"])
        self.assertNotIn("Astra", handoff["next_action"])

    def test_preview_reconciles_a_local_attempt_even_if_the_board_lags(self):
        args = self.lane("lag", {10: "XN"})
        job = d.prepare("10/C-0", "START", json.loads(args.execute.read_text()), args)
        args.execute = None
        for status in ("RUNNING", "RECONCILE", "PROOF_PENDING", "READY-PROOF"):
            d.record(self.state, job, status)
            prior, sibling = d.tick(args)["preview"]["handoffs"]
            self.assertIn("Reconcile", prior["next_action"])
            self.assertNotIn("--preflight", prior["next_action"])
            self.assertIn("Ember", sibling["next_action"])

    def test_browser_dispatcher_never_takes_programmatic_tasks(self):
        args = self.lane("browser", {10: "NX"})
        path = self.root / self.plans[10].lane_path
        path.write_text(path.read_text().replace("- **Programmatic dispatch:** on", ""))
        report = d.queue(args)
        self.assertIn("existing dispatcher", report["holds"][0])
        self.assertEqual(report["preview"]["handoffs"], [])
        self.assertFalse(report["candidates"])
        self.assertFalse(self.boards[10])

    def test_sibling_capacity_counts_uncertain_receipt_once_even_if_board_lags(self):
        args = self.lane("lag", {10: "N", 11: "XS"}, cap=2)
        job = d.prepare("10/C-0", "EMBER", json.loads(args.execute.read_text()), args)
        d.record(self.state, job, "RECONCILE")
        # A scoped pass must still see its sibling even before the reservation is visible.
        args.lane, args.plan = None, 11
        args.preflight, args.execute = args.execute, None
        for visible in (False, True):
            with self.subTest(visible=visible):
                if visible:
                    self.claim([job], "deploy", self.state)
                report = d.tick(args)
                self.assertEqual([r["card"] for r in report["prepared"]], ["C-0"], report)

    def test_pending_hosted_proof_keeps_scope_without_a_worker_resume(self):
        args = self.lane("pending", {10: "X", 11: "NN"}, cap=2,
                         paths={"10/C-0": "src", "11/C-0": "src/shared", "11/C-1": "docs"})
        permit = json.loads(args.execute.read_text())
        job = d.prepare("10/C-0", "START", permit, args)
        self.claim([job], "deploy", self.state)
        self.boards[10]["C-0"].update(state="resume waiting", resume="8")
        d.record(self.state, job, "PROOF_PENDING", proof_deadline="later")
        # A separate permit for another author must neither poll nor reassign this holder.
        del permit["cards"]["10/C-0"]
        args.execute.write_text(json.dumps(permit))
        with patch.object(d, "resume_proof") as resume:
            report = d.tick(args)
            resume.assert_not_called()
        self.assertEqual([r["card"] for r in report["results"]], ["C-1"], report)
        self.assertIn("overlap", report["skipped"][0]["reason"])
        self.assertEqual(report["holds"], [])
        self.assertNotIn("ADMIT RESUME", "\n".join(report["lines"]))
        d.record(self.state, job, "RECONCILE", proof_deadline="later")
        self.assertNotIn("ADMIT RESUME", "\n".join(d.queue(args, permit)["lines"]))

    def test_simultaneous_passes_serialize_claim_then_allow_disjoint_work(self):
        first = self.lane("first", {10: "NX"}, paths={"10/C-0": "docs", "10/C-1": "src/a"})
        other = self.lane("other", {11: "NSX"}, paths={"11/C-0": "docs/sub", "11/C-1": "src",
                                                       "11/C-2": "src/ab"})
        claiming, claimed, finish = Event(), Event(), Event()
        workers = Barrier(3, timeout=10)

        def claim(jobs, session, state):
            if jobs[0].spec.lane == "first":
                claiming.set()
                self.assertTrue(claimed.wait(10))
            return self.claim(jobs, session, state)

        def work(**kw):
            if kw["plan"] == "10":
                kw["on_start"]("a" * 40)
                workers.wait()
                self.assertTrue(finish.wait(10))
                return dict(status="READY-PROOF")
            return self.work(**kw)

        self.stub(d, "claim", claim)
        self.stub(d.runner, "run_card", work)
        with ThreadPoolExecutor(max_workers=9) as pool:
            running = pool.submit(d.tick, first)
            try:
                self.assertTrue(claiming.wait(10))
                contenders = [pool.submit(d.tick, lane) for lane in (first, other) * 4]
                for contender in contenders:
                    with self.assertRaises(BlockingIOError):
                        contender.result(timeout=5)
                claimed.set()
                workers.wait()
                self.assertEqual([r["status"] for r in d.receipts(self.state)], ["RUNNING"] * 2)
                report = d.tick(other)
                self.assertEqual([r["card"] for r in report["results"]], ["C-2"])
                self.assertEqual(sum("overlap" in s["reason"] for s in report["skipped"]), 2)
            finally:
                claimed.set()
                finish.set()
            self.assertEqual([r["status"] for r in running.result()["results"]], ["READY-PROOF"] * 2)
        self.assertEqual(len(d.receipts(self.state)), 3)


def run_motion_relay(snapshot):
    """Run the real relay command with the load fixture's independent board read."""
    fixture = DispatchLoadTests()
    try:
        fixture.setUp()
        fixture.lane("motion", {142: "X"})
        fixture.boards[142] = json.loads(Path(snapshot).read_text())
        return d.main()
    finally:
        fixture.doCleanups()
