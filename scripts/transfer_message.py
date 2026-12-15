"""Print or check the shared fallback sentence in a continuing transfer."""

import argparse
import re
from pathlib import Path


def clause():
    source = Path(__file__).resolve().parents[1] / "agent/shared/workstreams/start-session.md"
    template = source.read_text(encoding="utf-8").split("### Give the handover an owner", 1)[1]
    return re.search(r"Only if scheduling [^.]+\.", template).group()


def sender_clause():
    return "Save this rule intact in the reminder. " + clause()


def problems(message, *, sender=False):
    text = " ".join(message.split())
    rule = sender_clause() if sender else clause()
    if text.count(rule) != 1:
        return ["Copy the conditional sentence intact exactly once: " + rule]
    rest = text.replace(rule, "")
    if re.search(r"\b(request|seek|ask for) (?:\w+ ){0,2}(registration|standby|appointment)\b", rest, re.I):
        return ["An appointed recipient reports their ID and first result. The Lead records it."]
    if re.search(r"\b(manual(?:ly)?|human (?:backup|return)|named (?:person|return))\b", rest, re.I):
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
        print("Conditional fallback intact. Verify the actual grant and destination separately.")
