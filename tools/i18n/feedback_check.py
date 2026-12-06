#!/usr/bin/env python3
"""The feedback queue's gate: every item closed or explicitly deferred, and
every closed item has evidence the check can see.

Reads docs/feedback-queue.md, prints a summary and exits 1 while anything is
still open, so a release cannot start on a stale queue.

Usage:
  feedback_check.py            # summary and exit code
  feedback_check.py --list     # the open rows, then the summary
"""
from __future__ import annotations

import argparse
import re
import sys

try:  # Windows consoles default to a legacy code page
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
QUEUE = REPO / "docs" / "feedback-queue.md"
CLOSED = {"проверено", "closed", "verified"}
DEFERRED = {"отложено", "deferred"}
OPEN = {"new", "описано", "переведено", "подключено", "in progress", "open"}


def rows() -> list[dict[str, str]]:
    """Every `| FB-… |` row of the queue, by the header's column names."""
    if not QUEUE.exists():
        return []
    cols: list[str] = []
    out: list[dict[str, str]] = []
    for line in QUEUE.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == "ID":
            cols = cells
            continue
        if not cells or not cells[0].startswith("FB-") or not cols:
            continue
        row = dict(zip(cols, cells))
        row["_line"] = str(len(out) + 1)
        out.append(row)
    return out


def catalog() -> set[str]:
    keys: set[str] = set()
    for name in ("ru.tsv", "items-ru.tsv"):
        p = REPO / "locales" / name
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if "\t" in line and not line.startswith("#plural"):
                    keys.add(line.split("\t", 1)[0])
    return keys


def status(row: dict[str, str]) -> str:
    for col in ("Статус", "Status", "status"):
        if col in row:
            return row[col].strip().lower()
    return ""


def cell(row: dict[str, str], *names: str) -> str:
    for n in names:
        if n in row and row[n] not in ("", "—", "-"):
            return row[n]
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true", help="print the open rows")
    args = ap.parse_args()

    if not QUEUE.exists():
        print(f"no queue at {QUEUE}", file=sys.stderr)
        return 2

    keys = catalog()
    items = rows()
    open_rows = [r for r in items if status(r) in OPEN or status(r) == ""]
    deferred = [r for r in items if status(r) in DEFERRED]
    closed = [r for r in items if status(r) in CLOSED]

    problems: list[str] = []
    for r in closed:
        evidence = cell(r, "Доказательство", "Evidence")
        if not evidence:
            problems.append(f"{r['ID']}: проверено без доказательства")
            continue
        if evidence.endswith((".png", ".json")):
            if not any((REPO / part).exists() for part in (evidence, f"target/shots/{evidence}")):
                problems.append(f"{r['ID']}: нет файла {evidence}")
        key = cell(r, "Что видно", "What").strip("`")
        kind = cell(r, "Класс", "Class").lower()
        if key and "каталог" in kind and key not in keys:
            problems.append(f"{r['ID']}: «{key}» нет в каталоге")

    for r in deferred:
        if not cell(r, "Доказательство", "Evidence"):
            problems.append(f"{r['ID']}: отложено без причины")

    if args.list:
        for r in open_rows:
            print(f"{r['ID']}\t{cell(r, 'Страница/вкладка', 'Page')}\t{cell(r, 'Что видно', 'What')}")

    print(f"очередь: {len(items)} · проверено {len(closed)} · отложено {len(deferred)} · открыто {len(open_rows)}")
    for p in problems:
        print(f"  ! {p}")

    if open_rows or problems:
        print("релиз заблокирован: закройте открытые пункты или отложите их с причиной",
              file=sys.stderr)
        return 1
    print("очередь чиста: можно готовить релиз (сборка и публикация — по подтверждению)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
