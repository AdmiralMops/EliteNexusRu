"""What is left to translate in one file: the prose literals a page draws that the catalog has no row for.

    python tools/i18n/worklist.py pages/fleet.rs
    python tools/i18n/worklist.py pages/fleet.rs --all    # every prose literal, drawn or not

The list is what a page's translation needs, in the order the page reads: strings already in the catalog are
skipped, keys and game data are filtered out by `common.prose` and by the call the literal is in.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def catalog_keys():
    keys = set()
    for name in ("ru.tsv", "items-ru.tsv"):
        path = os.path.join(common.ROOT, "locales", name)
        if not os.path.exists(path):
            continue
        for english, _forms, _line in common.catalog_rows(path):
            keys.add(english)
    return keys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="a path fragment, e.g. pages/fleet.rs or fleet/plan")
    parser.add_argument("--all", action="store_true", help="also list literals no drawing call takes")
    args = parser.parse_args()

    keys = catalog_keys()
    seen = {}
    for path in common.rust_files():
        rel = os.path.relpath(path, common.ROOT).replace(os.sep, "/")
        if args.path not in rel:
            continue
        source = common.without_tests(open(path, encoding="utf-8", errors="replace").read())
        for text, start, _end, _line in common.literals(source):
            if not common.prose(text) or text in keys or text in seen:
                continue
            drawn = common.is_text_call(common.text_call(source, start))
            if drawn or args.all:
                seen[text] = drawn
    missing = sorted(seen, key=lambda t: (len(t), t))
    print(f"{args.path}: {len(missing)} strings left")
    for text in missing:
        print(text.replace("\t", " ").replace("\n", " "))
    return 0


if __name__ == "__main__":
    sys.exit(main())
