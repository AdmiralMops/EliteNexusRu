"""Every English string the interface draws, as JSONL: the translation's work list.

    python tools/i18n/extract.py                 # the interface's text -> target/i18n/strings.jsonl
    python tools/i18n/extract.py --all           # every prose-like literal, drawn or not
    python tools/i18n/extract.py --stats         # only the table, write nothing

Each line: `{"file", "line", "fn", "call", "text"}`. The file is what `wrap.py` edits and what `validate.py`
counts the translation against, so neither has to read the sources again.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def enclosing_fn(source, offset):
    """The `fn` this literal sits in, for grouping the work by screen and for the translator's context."""
    window = source[max(0, offset - 8000):offset]
    found = ""
    for match in common.re.finditer(r"\bfn\s+([A-Za-z_][A-Za-z0-9_]*)", window):
        found = match.group(1)
    return found


def collect(all_literals=False):
    rows = []
    for path in common.rust_files():
        source = common.without_tests(open(path, encoding="utf-8", errors="replace").read())
        rel = os.path.relpath(path, common.ROOT).replace("\\", "/")
        for text, offset, _end, line in common.literals(source):
            if not common.prose(text):
                continue
            call = common.text_call(source, offset)
            drawn = common.is_text_call(call)
            if not drawn and not all_literals:
                continue
            rows.append({
                "file": rel,
                "line": line,
                "fn": enclosing_fn(source, offset),
                "call": call,
                "text": text,
            })
    return rows


def module_of(rel):
    """`pages/market.rs` -> `market`: the screen the work is grouped by."""
    parts = rel.split("/")
    if "pages" in parts:
        index = parts.index("pages")
        rest = parts[index + 1:]
        return rest[0].removesuffix(".rs") if len(rest) == 1 else "/".join(rest).removesuffix(".rs")
    return parts[-1].removesuffix(".rs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="every prose-like literal, whether drawn or not")
    parser.add_argument("--stats", action="store_true", help="only print the table")
    parser.add_argument("--out", default=os.path.join(common.ROOT, "target", "i18n", "strings.jsonl"))
    args = parser.parse_args()

    rows = collect(all_literals=args.all)
    unique = {}
    for row in rows:
        unique.setdefault(row["text"], row)

    by_module = {}
    for row in unique.values():
        module = module_of(row["file"])
        count, chars = by_module.get(module, (0, 0))
        by_module[module] = (count + 1, chars + len(row["text"]))

    print(f"occurrences: {len(rows)}   unique: {len(unique)}   characters: {sum(len(t) for t in unique)}")
    print(f"{'module':22}{'unique':>7}{'chars':>8}")
    for module, (count, chars) in sorted(by_module.items(), key=lambda item: -item[1][1])[:40]:
        print(f"{module:22}{count:7}{chars:8}")

    if args.stats:
        return 0
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as handle:
        for row in sorted(rows, key=lambda row: (row["file"], row["line"])):
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
