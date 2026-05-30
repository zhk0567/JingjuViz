"""Count Chinese chars in report markdown files."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from paths import REPORT


def count(s: str) -> int:
    s = re.sub(r"^#+\s.*\n", "", s)
    s = re.sub(r"!\[.*?\]\(.*?\)", "", s)
    return len(re.sub(r"\s", "", s))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    bad = 0
    for p in sorted(REPORT.glob("task*.md")):
        n = count(p.read_text(encoding="utf-8"))
        ok = n <= 800
        near = n >= 765
        tag = "OK" if ok and near else ("OVER" if n > 800 else "LOW")
        print(f"{p.name}: {n} {tag}")
        if not ok:
            bad += 1
    return 1 if args.strict and bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
