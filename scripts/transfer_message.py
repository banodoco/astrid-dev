"""Print or check the shared fallback sentence in a continuing transfer."""

import argparse
import re
from pathlib import Path

from workspace import get_workspace


def clause():
    source = get_workspace().paths["agent"] / "shared/workstreams/start-session.md"
    template = source.read_text(encoding="utf-8").split(
        "### Give the handover an owner", 1
    )[1]
    return re.search(r"Only if scheduling [^.]+\.", template).group()


def sender_clause():
    return "Save this rule intact in the reminder. " + clause()


def seeks_appointment(text):
    return re.search(
        r"\b(request|seek|ask for) (?:\w+ ){0,2}(registration|standby|appointment)\b",
        text,
        re.I,
    )


def problems(message, *, sender=False):
    text = " ".join(message.split())
    rule = sender_clause() if sender else clause()
    if text.count(rule) != 1:
        return ["Copy the conditional sentence intact exactly once: " + rule]
    if sender and not re.search(
        r"\br[0-9]+-(?:lead|[a-z0-9]+(?:-[a-z0-9]+)*-orchestrator)(?![\w-])",
        message.strip().splitlines()[0],
    ):
        return [
            "Name the chat on the first line, e.g. r17-h3-orchestrator. Keep the board sign-off."
        ]
    rest = text.replace(rule, "")
    if seeks_appointment(rest):
        return [
            "An appointed recipient reports their ID and first result. The Lead records it."
        ]
    if re.search(
        r"\b(manual(?:ly)?|human (?:backup|return)|named (?:person|return))\b",
        rest,
        re.I,
    ):
        return ["Remove the second fallback instruction outside the failure condition."]
    return []


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path, help="one finished transfer draft")
    args = parser.parse_args()
    if args.check is None:
        print(sender_clause())
    else:
        errors = problems(args.check.read_text(encoding="utf-8"), sender=True)
        if errors:
            parser.error(" ".join(errors))
        print(
            "Conditional fallback intact. Verify the actual grant and destination separately."
        )
