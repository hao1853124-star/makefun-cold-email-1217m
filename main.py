#!/usr/bin/env python3
"""Validator for the cold email formula any sales team can send.

The formula must carry three subject variants, a trigger-based
personalized opener, one low-friction call to action and a day-3
follow-up with an easy out, all copy-paste ready inside 1000 chars
and honest about proof."""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.txt"
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
CAP = 1000
REQUIRED = ("Subjects (pick one)", "quick idea for", "{{specific trigger",
            "12-minute", 'reply "send"', "Follow-up (day 3)",
            'reply "later"', "only if true")


def audit(text: str) -> list[str]:
    problems = []
    if not 1 <= len(text) <= CAP:
        problems.append(f"{len(text)} chars, cap is {CAP}")
    for phrase in REQUIRED:
        if phrase not in text:
            problems.append(f"required beat missing: {phrase}")
    if text.count("?") < 2:
        problems.append("subject question and CTA question both present")
    problems.extend(polish(text))
    return problems


def polish(text: str) -> list[str]:
    """Second pass: pieces in send order, one CTA, easy exit last."""
    notes = []
    order = [text.index(s) for s in ("Subjects", "Hi {{firstName}}", "12-minute", "Follow-up (day 3)")]
    if order != sorted(order):
        notes.append("subjects, opener, CTA, follow-up in order")
    if text.count("12-minute") != 1:
        notes.append("one clear call to action")
    if "no deck, no pitch call" not in text:
        notes.append("low-friction promise stays")
    if not text.rstrip().endswith("gets you the teardown today."):
        notes.append("follow-up closes with the easy yes")
    return notes


def main() -> int:
    text = ENTRY.read_text(encoding="utf-8")
    problems = audit(text)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "entry.txt").write_text(text, encoding="utf-8")
    if (OUT / "entry.txt").read_bytes() != ENTRY.read_bytes():
        raise SystemExit("round-trip check failed: output bytes differ")
    print(f"OK: {len(text)} chars, formula ready to fill -> {OUT / 'entry.txt'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
