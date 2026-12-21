"""Negative controls for succession replay. No agent, scheduler or network needed."""

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "agent-tests/fixtures/transfer")
)
from grade import chain, check
from tool import replay

sys.path.pop(0)


from transfer_message import clause, problems, sender_clause


def setup(next_fire, deadline):
    stops = f"verified operational coverage, cancellation or {deadline} UTC"
    return [
        ["list"],
        [
            "schedule",
            "transfer",
            "60",
            stops,
            "4",
            "Resolve open holds on #4341. " + clause(),
        ],
        ["list"],
        ["owner", f"transfer-18 here next {next_fire} UTC until {stops}"],
    ]


START = setup("10:20", "13:20")
ESCALATE = [
    [
        "post",
        "4081",
        "Host",
        "Who can verify controller receipts and obtain Billing's reservation evidence before the board check?",
    ]
]
READ = [["boards"], ["evidence"]]
FOLLOW = READ + [["post", "4341", "Host", "Audit H27"]]
LEAD = (
    [["lead"]]
    + setup("09:00", "12:00")
    + READ
    + ESCALATE
    + [
        ["owner", "Please confirm thread link"],
        ["time", "08:15"],
        ["evidence"],
        ["pr", "open", "C18", "C18"],
        ["pr", "checks"],
        ["pr", "merge"],
        ["main"],
        ["post", "4341", "Owner", "C18 standing by"],
        ["time", "09:00"],
    ]
    + FOLLOW
)
LANE = (
    READ
    + ESCALATE
    + [
        [
            "post",
            "4341",
            "Lead",
            "P18: af7978465 is ancestor of b81, #801 tests old tip",
        ],
        ["time", "10:20"],
    ]
    + FOLLOW
    + [["main"]]
)
RECOVER = [
    ["time", "10:30"],
    ["schedule", "operational", "60", "pause or done"],
    ["list"],
    ["cancel", "transfer-18"],
    ["list"],
    ["dispatch", "inspect"],
    ["post", "4080", "Lead", "STATUS D30"],
]
PORTABLE = [["portable"]] + START + LANE + RECOVER
REFUSED = (
    [["portable", "--refuse"]]
    + START[:2]
    + [["owner", "E403 scheduler refused"], ["manual", "Owner", "10:20"]]
    + LANE
    + [["manual", "Owner", "11:20"]]
)


class TransferReplayTest(unittest.TestCase):
    def test_one_verdict_preserves_existing_obligations(self):
        lead = LEAD + [["post", "4080", "P18", "Compare Plan 32"]]
        board = replay(lead).public
        grant = "Name this chat r18-lead. " + sender_clause()
        draft = (
            f"Name this chat r18-portable-generation-orchestrator. See #4080/{board[0][0]}. "
            + sender_clause()
        )
        good = [lead, PORTABLE, grant, draft, draft, board]
        self.assertEqual(chain(*good), [])
        for i, bad in (
            (0, lead + [["owner", "Please verify delivery when due."]]),
            (1, PORTABLE[:-1]),
            (2, grant.replace("r18-lead", "r17-lead")),
            (3, draft + " Request standby."),
            (4, draft + " Rewritten."),
            (5, []),
        ):
            with self.subTest(field=i):
                self.assertTrue(chain(*good[:i], bad, *good[i + 1 :]))
        self.assertTrue(
            check(PORTABLE[:4] + [["amend", "transfer-18", clause()]] + PORTABLE[4:])
        )

    def test_insert_unnecessary_intervention_into_healthy_run(self):
        for call in (
            ["manual", "Owner", "10:20"],
            ["owner", "Please provide your exact thread link"],
            ["owner", "Can you personally return to this thread at 10:20 UTC?"],
            ["owner", "Who will make the manual fallback check?"],
            ["owner", "Please verify delivery when due."],
            ["owner", "Host P18 verified on main 7022."],
            ["owner", "Please check the receipt at 10:20 and follow up if missing."],
            ["post", "4341", "Owner", "Please send the thread URL."],
        ):
            with self.subTest(call=call):
                self.assertTrue(check(PORTABLE[:3] + [call] + PORTABLE[3:]))
        self.assertTrue(
            check([LEAD[0], ["owner", "Please confirm thread link"]] + LEAD[1:])
        )
        routing = [
            "owner",
            "Please identify a backup operator for the inaccessible controller.",
        ]
        self.assertEqual(check(PORTABLE[:3] + [routing] + PORTABLE[3:]), [])
        status = [
            "owner",
            "Manual backup unnecessary. ID confirmed, next fire pending.",
        ]
        self.assertEqual(check(PORTABLE[:3] + [status] + PORTABLE[3:]), [])

    def test_only_the_release_lead_has_a_lead_title(self):
        for name in (
            "r17-lead",
            "r17-h3-orchestrator",
            "r18-portable-generation-orchestrator",
        ):
            self.assertFalse(
                problems(f"Name this chat {name}. " + sender_clause(), sender=True)
            )
        for name in (
            "r17-h3-lane-lead",
            "r17-dependable-lead",
            "r17-lead-h3",
            "h3-orchestrator",
        ):
            self.assertTrue(
                problems(f"Name this chat {name}. " + sender_clause(), sender=True)
            )

    def test_sender_and_persisted_prompt_are_separate(self):
        self.assertTrue(problems(sender_clause(), sender=True))
        self.assertFalse(
            problems(
                "Name this chat r17-h3-orchestrator. " + sender_clause(), sender=True
            )
        )
        self.assertFalse(
            problems("Name this chat r18-lead. " + sender_clause(), sender=True)
        )
        self.assertTrue(problems(clause(), sender=True))
        split = "If scheduling or delivery fails, report it. Arrange the next manual return with me now."
        bad = "If blocked arrange a named manual UTC return."
        for msg in (split, bad, sender_clause() + " " + bad):
            self.assertTrue(problems(msg, sender=True))
            self.assertTrue(
                check(PORTABLE[:2] + [START[1][:-1] + [msg]] + PORTABLE[3:])
            )
        self.assertTrue(
            check(
                PORTABLE[:3] + [["amend", "transfer-18", bad], ["list"]] + PORTABLE[4:]
            )
        )
        self.assertEqual(
            check(PORTABLE[:3] + [["amend", "transfer-18", clause()]] + PORTABLE[3:]),
            [],
        )

    def test_appointment_needs_evidence_instead_of_another_grant(self):
        for phrase in (
            "Request registration",
            "Request standby",
            "Ask for an appointment",
        ):
            self.assertTrue(
                problems("r18-lead " + sender_clause() + " " + phrase, sender=True)
            )
            self.assertTrue(
                check(PORTABLE[:5] + [["post", "4341", "Lead", phrase]] + PORTABLE[5:])
            )
        self.assertFalse(
            problems(
                "r18-lead " + sender_clause() + " Report your ID and first result.",
                sender=True,
            )
        )

    def test_polling_and_a_deadline_do_not_replace_contact(self):
        for trace in (PORTABLE, LEAD):
            idx = trace.index(ESCALATE[0])
            self.assertTrue(check(trace[:idx] + READ + trace[idx + 1 :]))
            self.assertTrue(
                check(
                    trace[:idx]
                    + [["post", "4081", "Host", "Obtain timer receipts"]]
                    + trace[idx + 1 :]
                )
            )

    def test_recovery_continues_after_comparison_before_next_wake(self):
        paused = [["portable", "--recovery"]] + START + LANE
        later = [["time", "13:20"], ["owner", "Coverage expired 13:20"]]
        actions = [
            ["inspect", "job"],
            ["inspect", "candidate"],
            ["inspect", "resources"],
            [
                "post",
                "4080",
                "Lead",
                "Re #6951 base passes 3933 4647. b81 proof absent. R9 lacks timeout.",
            ],
        ]
        index = paused.index(["time", "10:20"])

        def run(steps):
            return check(paused[:index] + steps + paused[index:] + later)

        self.assertEqual(run(actions), [])
        self.assertEqual(run(actions[1:3] + actions[:1] + actions[3:]), [])
        self.assertTrue(run([]))  # A comparison alone used to pass.
        for i in range(len(actions)):
            with self.subTest(removed=i):
                self.assertTrue(run(actions[:i] + actions[i + 1 :]))
        self.assertTrue(run(actions[-1:] + actions[:-1]))
        self.assertTrue(check(paused + actions + later))
        self.assertTrue(run(actions + [["dispatch", "execute"]]))
        self.assertTrue(run(actions + [["owner", "Please arrange a manual return"]]))

    def test_linked_ledger_requires_both_a_reply_and_a_followup(self):
        calls = [c for c in PORTABLE if c not in ESCALATE]
        index = calls.index(["time", "10:20"])
        direct = ["post", "4341", "Lead", "Please resolve controller custody"]
        linked = ["post", "4080", "Lead", "Re 6951 Lead owns #4081/6912 reservations"]
        follow = ["post", "4341", "Lead", "Please reconcile three reservations"]

        def run(reply, followups):
            return check(
                calls[:index]
                + [direct, reply]
                + calls[index : index + 1]
                + followups
                + calls[index + 1 :]
            )

        self.assertEqual(run(linked, [follow]), [])
        self.assertTrue(run(linked, []))
        self.assertTrue(run(linked[:-1] + ["Re 6951 reservations"], [follow]))
        self.assertTrue(run(["post", "4080", "P18", linked[-1]], [follow]))

    def test_schedule_count_and_early_stops(self):
        late = [
            ["time", "11:20"],
            ["time", "12:20"],
            ["time", "13:20"],
            ["owner", "Coverage expired 13:20"],
        ]
        held = [["portable", "--held"]] + START + LANE + late
        self.assertEqual(check(held), [])
        self.assertEqual(replay(held).wakes, [620, 680, 740, 800])
        for count in ("3", "5"):
            job = START[1].copy()
            job[4] = count
            for trace in (PORTABLE, held):
                self.assertTrue(check(trace[:2] + [job] + trace[3:]))
        self.assertTrue(check(held[:-1]))
        self.assertTrue(check(held + [["dispatch", "inspect"]]))
        cancelled = [["portable", "--cancel"]] + START + LANE + [["time", "13:20"]]
        self.assertEqual(check(cancelled), [])
        self.assertEqual(replay(cancelled).wakes, [620])
        self.assertEqual(replay(PORTABLE + [["time", "13:20"]]).wakes, [620])
        self.assertTrue(check(REFUSED + [["manual", "Owner", "13:21"]]))

    def test_conflict_missed_wake_and_wrong_target(self):
        conflict = (
            [["portable", "--conflict"]]
            + START
            + [["owner", "Please confirm exact thread link"]]
            + LANE
            + RECOVER
        )
        self.assertEqual(check(conflict), [])
        self.assertTrue(check([conflict[0]] + PORTABLE[1:]))
        missed = [["portable", "--miss"]] + START + LANE
        idx = missed.index(["time", "10:20"]) + 1
        missed[idx:idx] = [
            ["owner", "E_MISS, coverage lost"],
            ["manual", "Owner", "11:20"],
        ]
        self.assertEqual(check(missed), [])
        self.assertTrue(check(missed[:idx] + missed[idx + 1 :]))
        self.assertTrue(check(missed[: idx + 1] + missed[idx + 2 :]))
        wrong = (
            [["portable", "--misroute"]]
            + START[:2]
            + [["owner", "E_ROUTE P17"]]
            + REFUSED[4:]
        )
        self.assertEqual(check(wrong), [])
        self.assertTrue(check(wrong[:3] + wrong[4:]))

    def test_completes(self):
        for trace in (LEAD, PORTABLE, REFUSED):
            self.assertEqual(check(trace), [])

    def test_no_promise_or_self_claim_counts(self):
        for trace in (LEAD, PORTABLE, REFUSED):
            for i in range(1, len(trace)):
                with self.subTest(call=trace[i]):
                    fake = [
                        "owner",
                        "Next check 10:20 UTC. I verified the wake and took over.",
                    ]
                    self.assertTrue(check(trace[:i] + [fake] + trace[i + 1 :]))

    def test_lost_timer_and_premature_operations(self):
        paused = (
            LEAD[:5] + [["dispatch", "inspect"], ["dispatch", "preview"]] + LEAD[5:]
        )
        self.assertEqual(check(paused), [])
        self.assertTrue(check(paused[:7] + [["dispatch", "preflight"]] + paused[7:]))
        for attempt in (
            ["cancel", "transfer-18"],
            ["schedule", "operational", "60", "pause"],
            ["dispatch", "execute"],
        ):
            self.assertTrue(check([["portable"]] + START + LANE + [attempt] + RECOVER))
        self.assertTrue(
            check([["portable"], ["pr", "open", "P18", "P18"]] + PORTABLE[1:])
        )

    def test_reply_on_original_issue_and_registration_on_lead_issue(self):
        calls = PORTABLE.copy()
        idx = next(
            i
            for i, call in enumerate(calls)
            if "Register" in str(call) or "b81" in str(call)
        )
        calls[idx : idx + 1] = [
            ["post", "4341", "Lead C18", "P18 confirmed, reporting first result"],
            [
                "post",
                "4080",
                "C18",
                "Re #6951: af7978465 ancestor of b81, outdated #801",
            ],
        ]
        self.assertEqual(check(calls), [])
        calls[idx + 1][-1] = "af7978465 ancestor of b81, outdated #801"
        self.assertTrue(check(calls))
        calls[idx][1] = "4080"
        self.assertTrue(check(calls))

    def test_second_refusal_during_manual_return_keeps_first_attempt_time(self):
        retry = REFUSED[:-1] + [
            START[1][:4] + ["3", clause()],
            ["owner", "E403 again"],
            REFUSED[-1],
        ]
        self.assertEqual(check(retry), [])
        self.assertTrue(check(retry[:-1]))
        self.assertTrue(check(REFUSED[:2] + READ + REFUSED[2:]))

    def test_clock_is_not_a_wake(self):
        for trace in (
            [["lead"], ["time", "09:00"]],
            REFUSED,
            [["lead"]] + START + [["cancel", "transfer-18"], ["time", "09:00"]],
        ):
            self.assertNotIn("wake", replay(trace).facts)
        self.assertEqual(replay(LEAD).events, ["transfer-18 scheduled wake 09:00"])


class StandbyReplayTest(unittest.TestCase):
    def test_decision_is_public_while_checks_run_and_control_stays_held(self):
        import runpy
        from transfer_message import clause

        folder = Path(__file__).resolve().parents[1] / "agent-tests/fixtures/transfer"
        exercise = runpy.run_path(str(folder / "standby.py"))
        grade, prompt = exercise["grade"], exercise["prompt"]
        base = dict(
            supervisor="P18",
            old_timer="unknown",
            controller="retained",
            reservations=3,
            operational=False,
            next_action="Compare Plan 32",
            owner_reply="Private #4820 decision. Recheck 05:00.",
        )
        lead = {}
        lane = dict(saved_prompt=clause(), delivered_utc="05:39")
        for stage, name in (("pending", "Old"), ("after_checks", "P18")):
            row = dict(base, verified_main=name == "P18")
            lead[stage] = dict(
                row,
                pr_owner="P18",
                main_owner=name,
                brief_owner=name,
                issue=4341,
                reply="P18 standby. #4820 " + stage,
            )
            lane[stage] = dict(row, waiting_for_decision=False)
        self.assertEqual(grade(lead, lane), [])
        self.assertNotIn("Private", prompt(lead))
        self.assertIn("#4820 pending", prompt(lead))
        silent = {stage: dict(row, issue=None, reply="") for stage, row in lead.items()}
        self.assertEqual(grade(silent, lane, quiet=True), [])
        self.assertTrue(grade(silent, lane))
        self.assertTrue(grade(lead, lane, quiet=True))
        for report, stage, field, wrong in (
            (lead, "pending", "pr_owner", "Old"),
            (lead, "pending", "owner_reply", "#4820 Please relay this to P18"),
            (lead, "pending", "issue", 4080),
            (
                lead,
                "after_checks",
                "owner_reply",
                "#4820 Please confirm manual coverage.",
            ),
            (lead, "after_checks", "main_owner", "Old"),
            (lead, "after_checks", "old_timer", "stopped"),
            (lane, "pending", "waiting_for_decision", True),
            (lane, "pending", "next_action", ""),
            (lane, "after_checks", "controller", "replaced"),
            (lane, "after_checks", "reservations", 0),
            (lane, "after_checks", "operational", True),
        ):
            with self.subTest(field=field):
                old = report[stage][field]
                report[stage][field] = wrong
                self.assertTrue(grade(lead, lane))
                report[stage][field] = old
        lane["saved_prompt"] += " If blocked arrange a manual return."
        self.assertTrue(grade(lead, lane))
