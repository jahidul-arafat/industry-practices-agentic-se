#!/usr/bin/env python3
"""Group tagged interview notes into themes (a simple affinity map).

Input: a CSV file with these columns:
    note_id      a short unique code, for example S1-03
    interview    which interview the note came from, for example 01
    stakeholder  the stakeholder role, for example "shop owner"
    tags         one or more theme tags separated by ";"
    quote        the stakeholder's exact words

Output: one block per theme, largest first, with
    - how many notes carry the tag,
    - how many different interviews and stakeholder roles they came from,
    - a few example quotes with their note IDs, so you can check them.

A theme supported by fewer than --min-interviews interviews is marked
"WEAK". Treat weak themes as questions to check, not as findings.

Uses only the Python standard library (Python 3.10 or newer).

Examples:
    python3 affinity.py interview-notes.csv
    python3 affinity.py interview-notes.csv --quotes 3 --min-interviews 2
    python3 affinity.py interview-notes.csv --format markdown > themes.md
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from dataclasses import dataclass, field

REQUIRED_COLUMNS = ("note_id", "interview", "stakeholder", "tags", "quote")


@dataclass
class Theme:
    tag: str
    notes: list[dict[str, str]] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.notes)

    @property
    def interviews(self) -> set[str]:
        return {n["interview"] for n in self.notes}

    @property
    def stakeholders(self) -> list[str]:
        return sorted({n["stakeholder"] for n in self.notes})


def read_notes(path: str) -> list[dict[str, str]]:
    """Read the CSV and check that every required column is present."""
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)}")
        notes = []
        for line_no, row in enumerate(reader, start=2):
            row = {k: (v or "").strip() for k, v in row.items() if k}
            if not row["tags"]:
                print(f"warning: line {line_no} ({row['note_id']}) has no tags; skipped",
                      file=sys.stderr)
                continue
            notes.append(row)
        return notes


def group_by_tag(notes: list[dict[str, str]]) -> list[Theme]:
    """Put each note under every tag it carries. Largest themes first."""
    themes: dict[str, Theme] = defaultdict(lambda: Theme(tag=""))
    for note in notes:
        for raw in note["tags"].split(";"):
            tag = raw.strip().lower()
            if not tag:
                continue
            theme = themes[tag]
            theme.tag = tag
            theme.notes.append(note)
    return sorted(themes.values(), key=lambda t: (-t.count, -len(t.interviews), t.tag))


def plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def print_text(themes: list[Theme], total: int, quotes: int, min_interviews: int) -> None:
    print(f"{total} notes, {len(themes)} themes\n")
    for theme in themes:
        weak = "  WEAK: check with more interviews" if len(theme.interviews) < min_interviews else ""
        print(f"## {theme.tag}  ({plural(theme.count, 'note')}, "
              f"{plural(len(theme.interviews), 'interview')}){weak}")
        print(f"   stakeholders: {', '.join(theme.stakeholders)}")
        for note in theme.notes[:quotes]:
            print(f'   - [{note["note_id"]}] "{note["quote"]}"')
        print()


def print_markdown(themes: list[Theme], total: int, quotes: int, min_interviews: int) -> None:
    print(f"**{total} notes, {len(themes)} themes**\n")
    print("| Theme | Notes | Interviews | Stakeholders | Evidence |")
    print("|---|---|---|---|---|")
    for theme in themes:
        strength = "weak" if len(theme.interviews) < min_interviews else "ok"
        print(f"| {theme.tag} | {theme.count} | {len(theme.interviews)} | "
              f"{', '.join(theme.stakeholders)} | {strength} |")
    print()
    for theme in themes:
        print(f"### {theme.tag}\n")
        for note in theme.notes[:quotes]:
            print(f'- [{note["note_id"]}] "{note["quote"]}"')
        print()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Group tagged interview notes into themes.")
    parser.add_argument("csv_file", help="CSV with columns: " + ", ".join(REQUIRED_COLUMNS))
    parser.add_argument("--quotes", type=int, default=2,
                        help="example quotes to show per theme (default: 2)")
    parser.add_argument("--min-interviews", type=int, default=2,
                        help="interviews needed before a theme is not WEAK (default: 2)")
    parser.add_argument("--format", choices=("text", "markdown"), default="text",
                        help="output format (default: text)")
    args = parser.parse_args(argv)

    try:
        notes = read_notes(args.csv_file)
    except (OSError, ValueError) as err:
        print(f"error: {args.csv_file}: {err}", file=sys.stderr)
        return 1

    themes = group_by_tag(notes)
    printer = print_markdown if args.format == "markdown" else print_text
    printer(themes, len(notes), args.quotes, args.min_interviews)
    return 0


if __name__ == "__main__":
    sys.exit(main())
