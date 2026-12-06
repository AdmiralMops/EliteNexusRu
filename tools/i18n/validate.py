"""Checks the Russian catalog, and how much of the interface it covers.

    python tools/i18n/validate.py                # the catalog's own rows
    python tools/i18n/validate.py --coverage     # also compare with target/i18n/strings.jsonl

What it refuses, and why it matters:
  * a row without a tab, an empty side, or a duplicate English key — the catalog is compiled in and a
    duplicate silently wins by position;
  * placeholders that differ between the English and the Russian side — `formatx!` fills them by position,
    so a dropped `{}` prints the wrong number (the app would not crash, it would lie);
  * a Russian side that is just the English one — not a translation, and it hides missing work;
  * a Russian side that is far longer than the English one — a wrap risk on the narrow 1000 px layout.

`--coverage` prints the work left and the rows that no longer match any literal (dead keys, usually a typo).
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

CATALOGS = ("locales/ru.tsv",)


def check(path):
    problems = []
    seen = {}
    rows = 0
    chars = 0
    for english, forms, line in common.catalog_rows(path):
        rows += 1
        where = f"{path}:{line}"
        if not english.strip():
            problems.append(f"{where}: empty English side")
            continue
        if not forms:
            problems.append(f"{where}: no Russian side")
            continue
        if english in seen:
            problems.append(f"{where}: duplicate of line {seen[english]}: {english!r}")
        else:
            seen[english] = line
        for russian in forms:
            chars += len(russian)
            if not russian.strip():
                problems.append(f"{where}: empty Russian side")
                continue
            if russian == english:
                problems.append(f"{where}: Russian side is the English text: {english!r}")
            want, got = common.placeholders(english), common.placeholders(russian)
            if want != got:
                problems.append(f"{where}: placeholders {got} where the English has {want}: {english!r}")
            if len(russian) > max(80, len(english) * 2) and "{:" not in english:
                problems.append(
                    f"{where}: {len(russian)} characters for an {len(english)}-character string, a wrap risk"
                )
    return rows, chars, problems


def coverage(path, strings_path):
    if not os.path.exists(strings_path):
        print(f"no {strings_path}: run tools/i18n/extract.py first")
        return [], []
    wanted = set()
    with open(strings_path, encoding="utf-8") as handle:
        for line in handle:
            wanted.add(json.loads(line)["text"])
    translated = {english for english, _, _ in common.catalog_rows(path)}
    missing = wanted - translated
    dead = translated - wanted
    return sorted(missing), sorted(dead)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coverage", action="store_true", help="also count the interface's strings left to translate")
    parser.add_argument("--strings", default=os.path.join(common.ROOT, "target", "i18n", "strings.jsonl"))
    args = parser.parse_args()

    status = 0
    for catalog in CATALOGS:
        path = os.path.join(common.ROOT, catalog)
        if not os.path.exists(path):
            print(f"{catalog}: missing")
            return 1
        rows, chars, problems = check(path)
        print(f"{catalog}: {rows} rows, {chars} characters of Russian")
        for problem in problems:
            print(f"  problem: {problem}")
        status = 1 if problems else status
        if args.coverage:
            missing, dead = coverage(path, args.strings)
            print(f"  coverage: {len(missing)} of {len(missing) + rows} interface strings left, {len(dead)} dead rows")
            for english in dead[:20]:
                print(f"  dead: {english!r}")
    return status


if __name__ == "__main__":
    sys.exit(main())
