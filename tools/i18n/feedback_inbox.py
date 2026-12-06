#!/usr/bin/env python3
"""Read `feedback/inbox/` and add its items to the queue, so feedback can
arrive as files instead of messages in a chat.

One item per line, either `страница | что видно | как должно быть` or plain
text; a `.png` beside it is a page ticket for `feedback_scan.py`. New rows go
into the queue's open table as `new` with `?` where the class and the place are
still unknown, which is what the `описано` step fills in later. Read files move
to `feedback/done/`.

Usage:
feedback_inbox.py --dry-run # what would be added, no write
feedback_inbox.py # add rows, move the files
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import date
from pathlib import Path

try:  # Windows consoles default to a legacy code page
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

REPO = Path(__file__).resolve().parents[2]
QUEUE = REPO / "docs" / "feedback-queue.md"
INBOX = REPO / "feedback" / "inbox"
DONE = REPO / "feedback" / "done"
TEXT = {".md", ".txt"}
IMAGES = {".png", ".jpg", ".jpeg"}


def queue_lines() -> list[str]:
    if not QUEUE.exists():
        raise SystemExit(f"нет файла {QUEUE}")
    return QUEUE.read_text(encoding="utf-8").splitlines()


def open_section(lines: list[str]) -> tuple[int, int]:
    """The line range of the queue's open table (the `## Открытые` section)."""
    start = next((i for i, line in enumerate(lines) if line.startswith("## ") and "Открытые" in line), None)
    if start is None:
        raise SystemExit("в docs/feedback-queue.md нет раздела «## Открытые»")
    end = next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    return start, end


def append_at(lines: list[str]) -> int:
    """The index after the open table's last row (or its separator when it is empty)."""
    start, end = open_section(lines)
    at = start
    for j in range(start, end):
        if lines[j].startswith("| FB-") or re.match(r"^\|\s*-{3}", lines[j]):
            at = j
    return at


def seen(lines: list[str]) -> set[str]:
    """Normalised «Что видно» of every row, so a repeated item is skipped."""
    out: set[str] = set()
    cols: list[str] = []
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == "ID":
            cols = cells
            continue
        if not cols or not cells or not cells[0].startswith("FB-"):
            continue
        row = dict(zip(cols, cells))
        out.add(normalise(row.get("Что видно", "")))
    out.discard("")
    return out


def normalise(text: str) -> str:
    text = text.replace("`", "").replace("«", "").replace("»", "").strip()
    return re.sub(r"\s+", " ", text).strip().lower()


def next_id(lines: list[str]) -> int:
    """The next free id in the open range (FB-1xx); deferred rows keep their 2xx."""
    ids = [int(m.group(1)) for line in lines for m in re.finditer(r"^\| FB-(\d{3})", line)]
    open_ids = [i for i in ids if 100 <= i < 200]
    return (max(open_ids) if open_ids else 100) + 1


def item_text(line: str) -> tuple[str, str, str] | None:
    """(page, what, should) of one line, or None when the line is not an item."""
    line = line.strip()
    if not line or line.startswith("#") or line.startswith("<!--"):
        return None
    for mark in ("- ", "* ", "+ "):
        if line.startswith(mark):
            line = line[len(mark):].strip()
            break
    if line.startswith("|"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3:
            return cells[0], cells[1], cells[2]
        if len(cells) == 2:
            return "", cells[0], cells[1]
        if len(cells) == 1:
            return "", cells[0], ""
        return None
    parts = [p.strip() for p in line.split("|")]
    if len(parts) >= 3:
        return parts[0], parts[1], parts[2]
    return "", line, ""


def quote(text: str) -> str:
    text = text.strip()
    if not text:
        return "—"
    if text.startswith(("`", "«")):
        return text
    return f"`{text}`" if not any(ch.isalpha() and ch.isascii() is False for ch in text) else f"«{text}»"


def row(fb: int, page: str, what: str, should: str) -> str:
    page = page or "—"
    what = quote(what)
    should = f"«{should.strip().strip('«»')}»" if should.strip() else "—"
    return f"| FB-{fb} | {page} | вы | {what} | {should} | ? | ? | new | — |"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="print what would be added, write nothing")
    args = ap.parse_args()

    lines = queue_lines()
    known = seen(lines)
    at = append_at(lines)
    fb = next_id(lines)
    INBOX.mkdir(parents=True, exist_ok=True)

    files = sorted(p for p in INBOX.glob("*") if p.is_file()) if INBOX.exists() else []
    texts = [p for p in files if p.suffix.lower() in TEXT]
    images = [p for p in files if p.suffix.lower() in IMAGES]
    other = [p for p in files if p not in texts and p not in images]

    rows: list[str] = []
    added = 0
    duplicates = 0
    read: list[Path] = []
    for path in texts:
        read.append(path)
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            item = item_text(line)
            if item is None:
                continue
            page, what, should = item
            key = normalise(what)
            if not key:
                continue
            if key in known:
                duplicates += 1
                print(f"  = уже есть: {path.name}:{number}: {what}")
                continue
            known.add(key)
            rows.append(row(fb, page, what, should))
            print(f"  + FB-{fb}  {path.name}:{number}  {what}")
            fb += 1
            added += 1

    for path in images:
        print(f"  снимок: {path.name} — страница-тикет: feedback_scan.py --page <Page>")
    for path in other:
        print(f"  пропущен (не текст и не снимок): {path.name}")

    if args.dry_run:
        print(f"итого: добавилось бы {added}, повторов {duplicates}, снимков {len(images)}")
        return 0

    if rows:
        lines[at + 1:at + 1] = rows
        QUEUE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if read:
        DONE.mkdir(parents=True, exist_ok=True)
        for path in read:
            target = DONE / f"{date.today():%Y-%m-%d}-{path.name}"
            n = 2
            while target.exists():
                target = DONE / f"{date.today():%Y-%m-%d}-{path.stem}-{n}{path.suffix}"
                n += 1
            shutil.move(str(path), str(target))
    print(f"итого: добавлено {added}, повторов {duplicates}, снимков {len(images)}, файлов прочитано {len(read)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
