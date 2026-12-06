#!/usr/bin/env python3
"""Scan a whole page for text that never got translated, so a screenshot's
marked finds are not the only ones fixed.

A page ticket: you send one screenshot of a page, this scans every tab of it
(from two sources, optionally a third) and prints queue rows.

Usage:
  feedback_scan.py --page Colonisation
  feedback_scan.py --page Market --tabs station,browse --vision
  feedback_scan.py --page Statistics --tabs activity --markdown

Sources:
  1. dump   layout JSON of off-screen screenshots at 1000x760 and 1480x920
  2. code   literals drawn on the page that the catalog does not translate
  3. vision local model on crops of the PNG (slow; headers and painter text)

Rows come out in the queue's shape (see docs/feedback-queue.md); the script
never edits the queue, it only proposes lines.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

try:  # Windows consoles default to a legacy code page
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SHOTS = REPO / "target" / "shots"
CATALOG = REPO / "locales" / "ru.tsv"

# Words that are legitimately English on screen: game names, services, symbols.
ALLOW = {
    "edsm", "eddn", "edastro", "inara", "spansh", "edmc", "edd", "eddb",
    "scо", "sco", "fsd", "srv", "hud", "vr", "api", "id", "mcp", "ax", "cqc",
    "bgs", "dss", "fss", "psd", "ed", "fps", "gpu", "json", "xml", "tsv",
    "enter", "tab", "shift", "ctrl", "alt", "del", "esc", "page", "home",
    # layout dump vocabulary and harness ids, not text on screen
    "sidebar", "background", "header", "scroll", "table", "card", "row",
    "label", "value", "fields", "kind", "rect", "x", "y", "w", "h",
}
FORMAT_SPECK = re.compile(r"%[-+ #0-9.]*[a-zA-Z]")
BRACES = re.compile(r"\{[^{}]*\}")


def is_format(text: str) -> bool:
    """True when nothing but placeholders, numbers and punctuation is left."""
    rest = BRACES.sub(" ", FORMAT_SPECK.sub(" ", text))
    words = re.findall(r"[A-Za-zА-Яа-яЁё]{2,}", rest)
    return not words
SNAKE = re.compile(r"^[a-z0-9]+(_[a-z0-9]+)+$")
CAMEL = re.compile(r"^[A-Z][A-Za-z0-9]*(?:[A-Z][a-z]|[0-9])")
PATHLIKE = re.compile(r"[\\/]|^[A-Za-z]:|\.(json|tsv|log|xml|png|exe|ini)$")
CYRILLIC = re.compile(r"[А-Яа-яЁё]")


def catalogs() -> set[str]:
    keys: set[str] = set()
    for name in ("ru.tsv", "items-ru.tsv"):
        path = REPO / "locales" / name
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if "\t" in line and not line.startswith("#plural"):
                keys.add(line.split("\t", 1)[0])
    return keys


def allowed(text: str, translated: set[str], extra: list[str]) -> bool:
    t = text.strip()
    if not t or len(t) < 3:
        return True
    low = t.lower()
    if CYRILLIC.search(t):
        return True
    if low in ALLOW or SNAKE.match(t) or PATHLIKE.search(t):
        return True
    if CAMEL.match(t) and " " not in t:
        return True
    if t in translated:
        return True
    if is_format(t):
        return True  # "{} {}" or "%d %b %Y": a format, not a sentence
    if t.startswith(")") or "} else" in t or t.startswith("&"):
        return True  # a fragment of Rust, not a string on screen
    if re.match(r"^[a-z0-9-]+-\{\}$", t):
        return True  # widget ids such as depot-needs-{}
    return any(x and x.lower() in low for x in extra)


def shot(page: str, tab: str | None, size: str, out: str) -> Path | None:
    cmd = ["powershell", "-NoProfile", "-File", "tools/dev/shot.ps1",
           "-Page", page, "-Out", out, "-Size", size]
    if tab:
        cmd += ["-Tab", tab]
    try:
        subprocess.run(cmd, cwd=REPO, check=True, capture_output=True, timeout=180)
    except Exception as err:  # noqa: BLE001 - a failed shot must not stop the scan
        print(f"  shot failed: {page}{'/' + tab if tab else ''} {size}: {err}",
              file=sys.stderr)
        return None
    png = SHOTS / f"{out}.png"
    return png if png.exists() else None


def from_dump(page: str, tabs: list[str], extra: list[str]) -> list[tuple[str, str]]:
    """Text without Cyrillic that the layout dumps list for the page."""
    hits: list[tuple[str, str]] = []
    translated = catalogs()
    for tab in (tabs or [None]):
        for size in ("1000x760", "1480x920"):
            name = f"scan-{page.lower()}-{tab or 'first'}-{size}".replace("/", "-")
            if not shot(page, tab, size, name):
                continue
            dump = SHOTS / f"{name}.layout.json"
            if not dump.exists():
                continue
            try:
                data = json.loads(dump.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            for value in walk(data):
                if isinstance(value, str) and not allowed(value, translated, extra):
                    hits.append((tab or "first", value.strip()))
    return hits


def walk(node):
    if isinstance(node, dict):
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)
    else:
        yield node


def from_code(page: str, extra: list[str]) -> list[tuple[str, str]]:
    """Literals the page's own source draws that the catalog does not translate."""
    translated = catalogs()
    names = {page.lower().replace(" ", "")}
    files = [p for p in (REPO / "crates/nexus-app/src/pages").rglob("*.rs")
             if p.stem.lower() in names or p.parent.stem.lower() in names]
    hits: list[tuple[str, str]] = []
    lit = re.compile(r'"((?:[^"\\]|\\.){3,160})"')
    for f in files:
        src = f.read_text(encoding="utf-8")
        for line_no, line in enumerate(src.splitlines(), 1):
            if line.lstrip().startswith("//"):
                continue
            drawn = any(k in line for k in (
                ".text(", "Label::new", "paragraph(", "button(", "th(", "td(",
                "heading(", "title(", "hint_text", "format!("))
            if not drawn:
                continue
            for m in lit.finditer(line):
                text = m.group(1)
                if allowed(text, translated, extra):
                    continue
                where = f"{f.relative_to(REPO).as_posix()}:{line_no}"
                hits.append((where, text))
    return hits


def from_vision(pngs: list[Path]) -> list[tuple[str, str]]:
    """Text a local vision model reads off the shot (crops only: 8 GB cards)."""
    try:
        sys.path.insert(0, str(Path.home() / ".dsh/playbook/tools"))
        import modlens_shim  # noqa: F401  # optional, absent until configured
    except Exception:
        pass
    rows: list[tuple[str, str]] = []
    for png in pngs:
        try:
            out = subprocess.run(
                ["npx", "@liustack/modlens", "read", str(png)],
                capture_output=True, text=True, timeout=300)
        except Exception:
            continue
        for line in out.stdout.splitlines():
            t = line.strip()
            if t and not CYRILLIC.search(t) and not allowed(t, catalogs(), []):
                rows.append((png.name, t))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True, help="sidebar page name, e.g. Colonisation")
    ap.add_argument("--tabs", default="", help="comma separated tab ids")
    ap.add_argument("--vision", action="store_true", help="also read the shots")
    ap.add_argument("--ignore", default="", help="extra substrings to ignore")
    ap.add_argument("--markdown", action="store_true", help="queue rows")
    args = ap.parse_args()

    tabs = [t.strip() for t in args.tabs.split(",") if t.strip()]
    extra = [x.strip() for x in args.ignore.split(",") if x.strip()]
    found = from_dump(args.page, tabs, extra) + from_code(args.page, extra)
    if args.vision:
        pngs = sorted(SHOTS.glob(f"scan-{args.page.lower()}-*.png"))
        found += from_vision(pngs)

    seen: set[str] = set()
    rows = []
    for where, text in found:
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        rows.append((where, text))

    if args.markdown:
        for i, (where, text) in enumerate(rows, 1):
            print(f"| FB-NEW-{i:03d} | {args.page} | скан | `{text}` | | {where} | ? | new | — |")
    else:
        for where, text in rows:
            print(f"{where}\t{text}")
        print(f"\n{len(rows)} candidates on {args.page}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
