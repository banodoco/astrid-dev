"""Bounded claim grammar; no native or continuation-close proof is implied."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import tempfile
import unittest

import otto_dev as dev
import release_carry as carry


class ContinuationClaimTests(unittest.TestCase):
    def setUp(self):
        self.ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=38,
                                   release=17, fields={"Status": "active"})

    def row(self, card, value=None):
        return SimpleNamespace(task_id=card, progress=value or dev._DEV_38_CONTINUATIONS[card][3])

    def guard(self, row, main=None, holder="author-a"):
        canonical = main if main is not None else dev._DEV_38_CONTINUATIONS[row.task_id][3]
        with patch.object(dev, "_dev_context", return_value=self.ctx), \
             patch.object(dev, "_dev_task_row", return_value=row), \
             patch.object(dev, "_dev_check_dependencies"), \
             patch.object(dev, "_dev_38_main_progress", return_value=canonical), \
             patch.object(dev, "_dev_reservation_problems", return_value=[]), \
             patch.object(dev, "_dev_plan_closures", return_value={}), \
             patch.object(dev, "_dev_38_source_evidence") as source:
            result = dev._dev_task_claim_guard(None, SimpleNamespace(card=row.task_id, holder=holder))
            return result, source.call_args

    def test_first_and_repeated_claim_keep_the_exact_historical_move(self):
        for card in dev._DEV_38_CONTINUATIONS:
            original = self.row(card)
            result, call = self.guard(original)
            self.assertEqual(result, [])
            self.assertTrue(call.kwargs["check_live_ref"])
            claimed = self.row(card, original.progress + "; holder: author-a")
            self.assertEqual(dev._dev_38_continuation_state(claimed)[1], "author-a")
            self.assertTrue(carry.MARKER.fullmatch(claimed.progress))
            self.assertTrue(claimed.progress.startswith(original.progress))
            result, call = self.guard(claimed, main=claimed.progress)
            self.assertEqual(result, [])
            self.assertFalse(call.kwargs["check_live_ref"])

    def test_competing_and_stale_claims_refuse(self):
        for card in dev._DEV_38_CONTINUATIONS:
            original = self.row(card)
            claimed = original.progress + "; holder: author-b"
            self.assertIn("already held", self.guard(self.row(card, claimed))[0][0])
            self.assertIn("canonical Progress", self.guard(original, main=claimed)[0][0])

    def test_wrong_and_duplicate_marker_holder_and_oversize_refuse(self):
        for card in dev._DEV_38_CONTINUATIONS:
            original = self.row(card).progress
            for bad in (original.replace("Release 17", "Release 18", 1), original + "; " + original,
                        original + "; holder: a; holder: b", original + "x" * 601,
                        original + "; [x] merged " + "a" * 40,
                        original + "; holder: a; [x] merged " + "a" * 40
                        + "; READY-PROOF u; proof v; claims left: none; holder: b"):
                with self.subTest(card=card, bad=bad[-60:]), self.assertRaises(ValueError):
                    self.guard(self.row(card, bad))

    def test_claim_effect_preserves_original_and_uses_compare_and_publish(self):
        for card in dev._DEV_38_CONTINUATIONS:
            with self.subTest(card=card), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                original = self.row(card).progress
                text = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                        "| --- | --- | --- | --- | --- | --- |\n"
                        f"| {card} outcome | S | 38-01 | scope | proof | {original} |\n")
                target = root / "tasks.md"
                target.write_text(text, encoding="utf-8")
                self.ctx.path = Path(".")
                self.ctx.tasks = text
                task = SimpleNamespace(task_id=card, progress=original, line=3)
                ws = SimpleNamespace(root=root)
                with patch.object(dev, "_dev_context", return_value=self.ctx), \
                     patch.object(dev, "_dev_task_row", return_value=task), \
                     patch.object(dev, "_dev_board", return_value={"number": 2693}), \
                     patch.object(dev, "_dev_38_main_progress", return_value=original), \
                     patch.object(dev, "_dev_post") as post:
                    effects = dev._dev_task_claim_effects(ws, SimpleNamespace(card=card, session="manager", holder="author-a"))
                    self.assertEqual(len(effects), 1)
                    post.assert_not_called()
                    effect = effects[0]
                    effect.apply()
                    self.assertIsNone(effect.apply())
                changed = target.read_text(encoding="utf-8")
                self.assertIn(original + "; holder: author-a", changed)
                # A stale checkout snapshot must never overwrite a later holder.
                target.write_text(text.replace(original, original + "; holder: author-b"), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "expected previous content"):
                    effect.apply()

    def test_main_progress_reads_exact_single_row_and_refuses_duplicate(self):
        import base64
        self.ctx.path = Path("plans/38-one-process-identity")
        card = self.row("38-02")
        text = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                f"| 38-02 outcome | S | 38-01 | scope | proof | {card.progress} |\n")
        path = "plans/38-one-process-identity/tasks.md"
        def encoded(content):
            return {"path": path, "encoding": "base64", "content": base64.b64encode(content.encode()).decode()}
        with patch.object(dev, "_dev_api", return_value=encoded(text)):
            self.assertEqual(dev._dev_38_main_progress(self.ctx, card), card.progress)
        with patch.object(dev, "_dev_api", return_value=encoded(text + text.splitlines()[-1] + "\n")):
            with self.assertRaisesRegex(ValueError, "parse canonical"):
                dev._dev_38_main_progress(self.ctx, card)
        with patch.object(dev, "_dev_api", return_value={"path": "wrong", "encoding": "base64", "content": ""}):
            with self.assertRaisesRegex(ValueError, "cannot read"):
                dev._dev_38_main_progress(self.ctx, card)

    def test_source_evidence_checks_exact_authorized_items_and_live_ref(self):
        for card, (number, branch, head, _) in dev._DEV_38_CONTINUATIONS.items():
            issue_for = {7405266570: 2086, 7405507925: 2086, 7406545521: 2696, 7406646893: 2693}
            author_for = {7405266570: "peteromallet", 7405507925: "AstridPseudon",
                          7406545521: "AstridPseudon", 7406646893: "peteromallet"}
            text = (f"{branch} {head} HANDOVER EVIDENCE claims left attest cessation 38-02 38-03 "
                    "Cessation: resolved main as the serializer sole dispatcher checked merged PR")
            comments = {identity: {"id": identity, "issue_url": f"https://api.github.com/repos/banodoco/astrid-dev/issues/{issue}",
                                   "user": {"login": author_for[identity]}, "body": text}
                        for identity, issue in issue_for.items()}
            pull = {"number": number, "state": "open", "head": {"ref": branch, "sha": head,
                     "repo": {"full_name": "banodoco/astrid-runtime"}}}
            def api(method, endpoint):
                identity = int(endpoint.rsplit("/", 1)[-1])
                return pull if "/pulls/" in endpoint else comments.get(identity, {})
            with self.subTest(card=card), patch.object(dev, "_dev_api", side_effect=api):
                dev._dev_38_source_evidence(self.ctx, self.row(card), check_live_ref=True)
                original = pull["head"]["sha"]
                pull["head"]["sha"] = "f" * 40
                with self.assertRaisesRegex(ValueError, "missing or moved"):
                    dev._dev_38_source_evidence(self.ctx, self.row(card), check_live_ref=True)
                pull["head"]["sha"] = original
                comments.pop(7405507925)
                with self.assertRaisesRegex(ValueError, "continuation evidence"):
                    dev._dev_38_source_evidence(self.ctx, self.row(card), check_live_ref=True)

    def test_holder_on_main_is_required_before_worker_acceptance(self):
        for card in dev._DEV_38_CONTINUATIONS:
            original = self.row(card).progress
            claimed = self.row(card, original + "; holder: author-a")
            with self.subTest(card=card), patch.object(dev, "_dev_38_main_progress", return_value=original):
                with self.assertRaisesRegex(ValueError, "holder must first be recorded on main"):
                    dev._dev_38_main_holder(self.ctx, claimed)
            with patch.object(dev, "_dev_38_main_progress", return_value=original + "; holder: author-b"):
                with self.assertRaisesRegex(ValueError, "holder must first be recorded on main"):
                    dev._dev_38_main_holder(self.ctx, claimed)
            with patch.object(dev, "_dev_38_main_progress", return_value=claimed.progress):
                self.assertEqual(dev._dev_38_main_holder(self.ctx, claimed), "author-a")

    def test_marker_posted_only_after_same_holder_is_on_main(self):
        for card in dev._DEV_38_CONTINUATIONS:
            with self.subTest(card=card), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                original = self.row(card).progress
                claimed = original + "; holder: author-a"
                text = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                        "| --- | --- | --- | --- | --- | --- |\n"
                        f"| {card} outcome | S | 38-01 | scope | proof | {claimed} |\n")
                (root / "tasks.md").write_text(text, encoding="utf-8")
                self.ctx.path = Path(".")
                self.ctx.tasks = text
                task = SimpleNamespace(task_id=card, progress=claimed, line=3)
                with patch.object(dev, "_dev_context", return_value=self.ctx), \
                     patch.object(dev, "_dev_task_row", return_value=task), \
                     patch.object(dev, "_dev_board", return_value={"number": 2693}), \
                     patch.object(dev, "_dev_38_main_progress", return_value=claimed), \
                     patch.object(dev, "_dev_comments", return_value=[]), \
                     patch.object(dev, "_dev_post", return_value="one-post") as post:
                    effects = dev._dev_task_claim_effects(SimpleNamespace(root=root),
                        SimpleNamespace(card=card, session="manager", holder="author-a"))
                    self.assertEqual(len(effects), 2)
                    self.assertEqual(effects[1], "one-post")
                    post.assert_called_once()

    def test_forged_local_close_does_not_authorize_review_or_completion(self):
        for card in dev._DEV_38_CONTINUATIONS:
            original = self.row(card).progress
            progress = (original + "; holder: author-a; [x] merged " + "a" * 40
                        + "; READY-PROOF u; proof v; claims left: none")
            target = self.row(card, progress)
            self.ctx.rows = [target]
            self.ctx.fields = {"Status": "active"}
            with self.subTest(card=card), \
                 patch.object(dev, "_dev_review_covered", return_value=[target]), \
                 patch.object(dev, "_dev_board_run", return_value="run"), \
                 patch.object(dev, "_dev_dependency_merge", side_effect=ValueError("unverified close")) as verify:
                with self.assertRaisesRegex(ValueError, "unverified close"):
                    dev._dev_review_author_evidence(None, self.ctx, self.row("R", "[ ]"), {}, {})
                verify.assert_called_once()
            with patch.object(dev, "_dev_context", return_value=self.ctx), \
                 patch.object(dev, "_dev_board", return_value={}), \
                 patch.object(dev, "_dev_plan_closures", return_value={}), \
                 patch.object(dev, "_dev_branch_pairs", return_value={}), \
                 patch.object(dev, "_dev_board_run", return_value="run"), \
                 patch.object(dev, "_dev_dependency_merge", side_effect=ValueError("unverified close")) as verify:
                with self.assertRaisesRegex(ValueError, "unverified close"):
                    dev._dev_complete_state(None, SimpleNamespace())
                verify.assert_called_once()

    def test_effects_refuse_holder_changed_after_guard(self):
        for card in dev._DEV_38_CONTINUATIONS:
            with self.subTest(card=card), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                original = self.row(card).progress
                changed = original + "; holder: author-b"
                text = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                        "| --- | --- | --- | --- | --- | --- |\n"
                        f"| {card} outcome | S | 38-01 | scope | proof | {changed} |\n")
                (root / "tasks.md").write_text(text, encoding="utf-8")
                self.ctx.path = Path(".")
                self.ctx.tasks = text
                task = SimpleNamespace(task_id=card, progress=changed, line=3)
                with patch.object(dev, "_dev_context", return_value=self.ctx), \
                     patch.object(dev, "_dev_task_row", return_value=task), \
                     patch.object(dev, "_dev_board", return_value={"number": 2693}), \
                     patch.object(dev, "_dev_38_main_progress", return_value=changed), \
                     patch.object(dev, "_dev_post") as post:
                    with self.assertRaisesRegex(ValueError, "state changed before claim effects"):
                        dev._dev_task_claim_effects(SimpleNamespace(root=root),
                            SimpleNamespace(card=card, session="manager", holder="author-a"))
                    post.assert_not_called()

    def test_competing_provisional_claims_use_main_as_serializer(self):
        for card in dev._DEV_38_CONTINUATIONS:
            original = self.row(card).progress
            a = self.row(card, original + "; holder: author-a")
            b = self.row(card, original + "; holder: author-b")
            # Both local drafts may exist while main is unchanged; neither can
            # authorize a worker before the checked Progress PR merges.
            self.assertEqual(self.guard(a, main=original, holder="author-a")[0], [])
            self.assertEqual(self.guard(b, main=original, holder="author-b")[0], [])
            with patch.object(dev, "_dev_38_main_progress", return_value=original):
                for local in (a, b):
                    with self.assertRaisesRegex(ValueError, "holder must first be recorded on main"):
                        dev._dev_38_main_holder(self.ctx, local)
            # After A wins main, B must refresh and cannot use its stale cell.
            self.assertEqual(self.guard(a, main=a.progress, holder="author-a")[0], [])
            self.assertIn("canonical Progress", self.guard(b, main=a.progress, holder="author-b")[0][0])
            with patch.object(dev, "_dev_38_main_progress", return_value=a.progress):
                self.assertEqual(dev._dev_38_main_holder(self.ctx, a), "author-a")
                with self.assertRaisesRegex(ValueError, "holder must first be recorded on main"):
                    dev._dev_38_main_holder(self.ctx, b)

    def test_prefixed_closed_state_is_detected_without_losing_marker(self):
        for card in dev._DEV_38_CONTINUATIONS:
            original = self.row(card).progress
            progress = (original + "; holder: author-a; [x] merged " + "a" * 40
                        + "; READY-PROOF https://example.test/ready; proof https://example.test/proof; claims left: none")
            target = self.row(card, progress)
            self.assertTrue(dev._dev_closed(target, self.ctx))
            self.assertTrue(carry.MARKER.fullmatch(progress))
            self.assertFalse(dev._dev_closed(self.row(card), self.ctx))

    def test_retained_prefix_is_only_for_completed_historical_continuations(self):
        for card in dev._DEV_38_CONTINUATIONS:
            original = self.row(card).progress
            held = original + "; holder: author-a"
            close = ("; [x] merged " + "a" * 40 + "; READY-PROOF https://example.test/ready"
                     + "; proof https://example.test/proof; claims left: none")
            retained = "Retained in " + held
            target = self.row(card, retained + close)
            with self.subTest(card=card):
                self.assertTrue(dev._dev_closed(target, self.ctx))
                self.assertEqual(dev._dev_38_continuation_state(target),
                                 (retained.split("; holder:")[0], "author-a", close[2:]))
                self.assertFalse(carry.MOVED.match(target.progress))
            for invalid in ("Retained in " + original, retained, "Retained in " + original + close,
                            "Retained in " + target.progress, target.progress + "; holder: b",
                            target.progress + close, target.progress.replace("Release 17", "Release 18")):
                with self.subTest(card=card, invalid=invalid), self.assertRaises(ValueError):
                    dev._dev_closed(self.row(card, invalid), self.ctx)

    def test_other_plan_is_not_the_exception(self):
        row = self.row("38-02")
        for number, release, repo in ((39, 17, "banodoco/astrid-dev"),
                                      (38, 16, "banodoco/astrid-dev"),
                                      (38, 17, "other/repo")):
            self.assertFalse(dev._dev_is_38_continuation(
                SimpleNamespace(number=number, release=release, repository=repo), row))


if __name__ == "__main__":
    unittest.main()
