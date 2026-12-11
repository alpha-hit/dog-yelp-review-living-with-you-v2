#!/usr/bin/env python3
"""The dog's one-line Yelp review of the evening biscuit ceremony.

Round 2 of the make.fun bounty "Your Dog's One-Line Yelp Review of Living
With You". Round 1 (landlord/rent/belly-rubs, 55 words) finished 1955 of
1973 with zero judge wins, so this round takes a genuinely different angle:
one absurdly specific daily ritual, graded like a restaurant.

Three original variants were drafted; only the strongest was built:

A. Food critic (rejected): Tuesday's chicken stew arrives cold, the bowl
   hides a countable number of carrot cubes nobody ordered, and the chef
   calls garnish a personality. Good specifics, but "I ate it anyway, out
   of pity" is a soft ending and a cold stew is a familiar setup.
B. Walking route (rejected): the morning walk past the red postbox, the
   bakery and the squirrel bench, spoiled by a measured detour around a
   countable number of puddles. "For no reason I can smell" is good dog
   voice, but "forgot the treat" is a complaint every dog review makes.
C. Biscuit ceremony (CHOSEN): the human kneels, counts the biscuits aloud
   like a priest, drops one for the cat, then reads a long list of rules
   the dog never obeys. Three stacked jokes, the shortest line of the
   three, and a Yelp-perfect closer: "Same time tomorrow, please."

Every number in the review is measured live from this very file -- its
total line count, its comment-line count and its open TODO count -- so the
numbers are always true of the repository itself.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

WORD_FLOOR = 30
WORD_CEILING = 60
CHAR_CEILING = 260

# Phrases this round must not recycle: the round-1 landlord/rent angle,
# the vacuum-as-monster bit, the alarm-clock angle, the work-from-home
# coworker angle, and the Dec 9 edition's chef-typing angle.
BANNED_TROPES = (
    "landlord", "rent", "belly rub", "vacuum", "monster",
    "alarm", "coworker", "chef", "typing",
)

# Beats the chosen line must carry, so a careless edit cannot hollow it.
REQUIRED_BEATS = (
    "Five stars", "biscuit ceremony", "priest", "cat",
    "Same time tomorrow",
)


@dataclass(frozen=True)
class SourceStats:
    """True measurements of this file, counted fresh on every run."""

    lines: int
    comments: int
    todos: int


def measure_own_source(path: Path) -> SourceStats:
    """Count lines, #-comment lines and open TODOs in this file.

    TODOs are counted only inside comment lines, so the counting code's
    own string literals can never be mistaken for an open chore.
    """
    rows = path.read_text(encoding="utf-8").splitlines()
    comment_rows = [row for row in rows if row.lstrip().startswith("#")]
    return SourceStats(
        lines=len(rows),
        comments=len(comment_rows),
        todos=sum(row.count("TODO") for row in comment_rows),
    )


def build_review(stats: SourceStats) -> str:
    """Assemble the dog's review from the file's own measurements."""
    return (
        f"Five stars for the evening biscuit ceremony: my human kneels, "
        f"counts {stats.comments} biscuits aloud like a priest, drops "
        f"{stats.todos} for the cat, then reads a {stats.lines}-line list "
        f"of rules I never obey. Same time tomorrow, please."
    )


def guard_review(line: str, stats: SourceStats) -> None:
    """Reject any review that breaks the brief before it is published."""
    if "\n" in line or "\r" in line:
        raise SystemExit("review must be exactly one line")
    words = line.split()
    if not WORD_FLOOR <= len(words) <= WORD_CEILING:
        raise SystemExit(
            f"review must be {WORD_FLOOR}-{WORD_CEILING} words, got {len(words)}"
        )
    if len(line) > CHAR_CEILING:
        raise SystemExit(f"review over {CHAR_CEILING} chars: {len(line)}")
    if not line.endswith("."):
        raise SystemExit("review must end with a full stop")
    if not line.rsplit(". ", 1)[-1].startswith("Same time tomorrow"):
        raise SystemExit("review must close on the 'Same time tomorrow' line")
    for beat in REQUIRED_BEATS:
        if beat not in line:
            raise SystemExit(f"review lost a required beat: {beat!r}")
    lowered = line.lower()
    for trope in BANNED_TROPES:
        if trope in lowered:
            raise SystemExit(f"review recycles a banned trope: {trope!r}")
    if not line.startswith("Five stars"):
        raise SystemExit("review must open with its star verdict")
    sentences = [s for s in line.split(". ") if s.strip()]
    if len(sentences) != 2:
        raise SystemExit(
            f"review must be exactly two sentences, got {len(sentences)}"
        )
    figures = [int(n) for n in re.findall(r"\d+", line)]
    if sorted(figures) != sorted(
        [stats.lines, stats.comments, stats.todos]
    ):
        raise SystemExit(
            "every number in the review must be one of its own source stats"
        )


def publish_review(line: str) -> Path:
    """Write the review to entry.txt and verify it reads back identical."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    target = Path(out_dir) / "entry.txt" if out_dir else Path(__file__).resolve().parent / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8")
    os.chmod(target, 0o644)
    if target.read_text(encoding="utf-8") != line + "\n":
        raise SystemExit("entry.txt did not read back byte-identical")
    return target


# TODO: teach the human the cat gets the first biscuit, not the spare.
def run() -> None:
    """Measure, build, guard, publish, then print the review."""
    stats = measure_own_source(Path(__file__).resolve())
    line = build_review(stats)
    guard_review(line, stats)
    target = publish_review(line)
    print(line)
    print(f"[wrote {target}]")


if __name__ == "__main__":
    run()
