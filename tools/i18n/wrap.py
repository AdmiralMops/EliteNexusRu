"""Wraps the interface's English literals in `t(...)` / `tr!`, so they come from the Russian catalog.

    python tools/i18n/wrap.py --dry-run            # what would change, per file
    python tools/i18n/wrap.py --only pages/market.rs --dry-run
    python tools/i18n/wrap.py --formats --only pages/market.rs    # format strings -> tr! (second pass)

Pass 1 (default) wraps literals with no placeholders — labels, buttons, titles, tooltips — in `t("…")`.
Pass 2 (`--formats`) renames the `format!` of a drawn format string to `tr!`, which resolves the Russian
template while the crate compiles (see `crates/nexus-i18n-macros`).

Both passes only touch a literal that is an argument of a drawing call (`common.TEXT_FNS`): a key, a JSON
field, a log line, a `const`, or a struct field is left alone, and so is everything inside `#[cfg(test)]`.

The literal's own source text is reused, escapes and raw strings included, so a `\\n` or an `r#"…"#` keeps
exactly the meaning it had.
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

# A file that already binds `t` (a local, a closure parameter, a field) gets the qualified call instead.
BINDS_T = re.compile(r"\b(fn|let|struct|enum|const|static)\s+t\b|\|t\b|\bt\s*:")


def already_wrapped(source, start):
    """Whether this literal already sits inside `t(...)`/`tr!(...)`: a second run must not wrap it again."""
    before = source[:start].rstrip()
    return before.endswith(("t(", "tr!(", "i18n::t("))


def drawn_literals(source, with_placeholders):
    """`(start, end, text)` of the literals a drawing call received, in source order."""
    out = []
    for text, start, end, _line in common.literals(source):
        if ("{" in text) != with_placeholders:
            continue
        if not common.prose(text):
            continue
        if already_wrapped(source, start):
            continue
        call = common.text_call(source, start)
        if not common.is_text_call(call):
            continue
        out.append((start, end, text))
    return out


def format_calls(source):
    """`(start, end)` of every `format!` whose template is a drawn argument: rename it to `tr!`."""
    out = []
    for text, start, _end, _line in common.literals(source):
        if "{" not in text:
            continue
        if not common.prose(text):
            continue
        call = common.text_call(source, start)
        if not common.is_text_call(call):
            continue
        # The `format!` that produced this template: walk back over `format!(` to its name.
        head = source[max(0, start - 40):start]
        match = re.search(r"\bformat!\s*\(\s*$", head)
        if not match:
            continue
        name_start = max(0, start - 40) + match.start()
        out.append((name_start, name_start + len("format!"), "tr!"))
    return out


def uses_local_t(source):
    head = common.without_tests(source)
    return bool(BINDS_T.search(head))


def add_import(source):
    """`use crate::i18n::t;` after the file's last `use`, unless it is already there or `t` is taken."""
    if "use crate::i18n::t;" in source:
        return source, True
    lines = source.split("\n")
    last_use = None
    for index, line in enumerate(lines[:400]):
        if line.startswith("use "):
            last_use = index
    if last_use is None:
        return source, False
    lines.insert(last_use + 1, "use crate::i18n::t;")
    return "\n".join(lines), True


def add_macro_import(source):
    """`use nexus_i18n_macros::tr;` after the file's last `use`, when the file now calls `tr!`."""
    if "use nexus_i18n_macros::tr;" in source or "tr!(" not in source:
        return source
    lines = source.split("\n")
    last_use = None
    for index, line in enumerate(lines[:400]):
        if line.startswith("use "):
            last_use = index
    if last_use is None:
        return source
    lines.insert(last_use + 1, "use nexus_i18n_macros::tr;")
    return chr(10).join(lines)


def wrap_file(path, apply, formats):
    source = open(path, encoding="utf-8").read()
    limit = source.find("#[cfg(test)]")
    head = source if limit == -1 else source[:limit]

    if formats:
        edits = format_calls(head)
        name = None
    else:
        literals = drawn_literals(head, with_placeholders=False)
        if not literals:
            return 0, 0
        name = "crate::i18n::t" if uses_local_t(head) else "t"
        edits = [(start, end, f"{name}({source[start:end]})") for start, end, _text in literals]

    if not edits:
        return 0, 0

    updated = head
    for start, end, replacement in sorted(edits, key=lambda item: item[0], reverse=True):
        updated = updated[:start] + replacement + updated[end:]

    if formats:
        updated = add_macro_import(updated)
    if name == "t":
        updated, imported = add_import(updated)
        if not imported:
            # No `use` block to add to: fall back to the qualified call everywhere.
            updated = re.sub(r"(?<![\w:])t\(", "crate::i18n::t(", updated)

    if apply:
        open(path, "w", encoding="utf-8", newline="\n").write(updated + ("" if limit == -1 else source[limit:]))
    return len(edits), len(set(edit[2] for edit in edits))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write the files (otherwise only report)")
    parser.add_argument("--dry-run", action="store_true", help="the default: report only, write nothing")
    parser.add_argument("--formats", action="store_true", help="pass 2: format strings become tr! calls")
    parser.add_argument("--only", default="", help="a path fragment: only files containing it")
    args = parser.parse_args()

    total = 0
    for path in common.rust_files():
        rel = os.path.relpath(path, common.ROOT).replace("\\", "/")
        if args.only and args.only not in rel:
            continue
        # The interface lives in nexus-app: the catalog and `tr!` are that crate's.
        if not args.only and not rel.startswith("crates/nexus-app/"):
            continue
        count, _unique = wrap_file(path, args.apply, args.formats)
        if count:
            print(f"{count:5}  {rel}")
            total += count
    print(f"\n{'wrapped' if args.apply else 'would wrap'} {total} literals")
    return 0


if __name__ == "__main__":
    sys.exit(main())
