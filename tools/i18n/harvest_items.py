"""Builds `locales/items-ru.tsv` from the game's own journal: the names the game itself prints in Russian.

    python tools/i18n/harvest_items.py            # scans every journal, writes the table
    python tools/i18n/harvest_items.py --dry-run  # only what it found

The journal carries `*_Localised` beside the symbol (`"Name":"phosphorus"`, `"Name_Localised":"Фосфор"`):
the game's own wording, in the language the game runs in, for the items this commander has actually met.
The table maps the English display name the app and EDDN use (`Phosphorus`) to that wording, keyed through
the fdevids CSVs so the key is the same string the rest of the app compares with.

A symbol with no row in the CSVs is skipped: its English display name is unknown, and guessing one would
put a wrong key in the table.
"""

import argparse
import csv
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

JOURNALS = os.path.expanduser(
    os.path.join("~", "Saved Games", "Frontier Developments", "Elite Dangerous", "Journal.*.log")
)

# The CSVs whose `symbol` names an item a commander can hold: everything the journal localises that way.
ITEM_CSVS = ("commodity.csv", "rare_commodity.csv", "material.csv", "microresources.csv", "outfitting.csv", "shipyard.csv")


def norm(symbol):
    """`$lowtemperaturediamond_name;`, `LowTemperatureDiamond`, `lowtemperaturediamond`: one key."""
    s = symbol.strip().strip("$;").lower()
    s = re.sub(r"_name$", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def load_symbols():
    """`norm(symbol)` -> the CSV's English display name, for every item the data knows."""
    out = {}
    for name in ITEM_CSVS:
        path = os.path.join(common.ROOT, "data", "fdevids", name)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                symbol = row.get("symbol") or row.get("Symbol") or ""
                display = (row.get("name") or row.get("Name") or "").strip()
                if symbol and display:
                    out.setdefault(norm(symbol), display)
    return out


def harvest(symbols):
    """`English name` -> the game's own Russian wording, newest journal last (the newest wins)."""
    found = {}
    files = sorted(glob.glob(JOURNALS))
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line.startswith("{"):
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                for key, value in event.items():
                    if not key.endswith("_Localised") or not isinstance(value, str):
                        continue
                    stem = key[: -len("_Localised")]
                    symbol = event.get(stem) or event.get(stem + "Symbol")
                    if not isinstance(symbol, str):
                        continue
                    english = symbols.get(norm(symbol))
                    # Only Russian wording: a game in English gives `Gold` for `Gold`, which is no row.
                    if english and value.strip() and re.search(r"[А-Яа-яЁё]", value):
                        found[english] = value.strip()
    return found, len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="print what was found, write nothing")
    parser.add_argument("--out", default=os.path.join(common.ROOT, "locales", "items-ru.tsv"))
    args = parser.parse_args()

    symbols = load_symbols()
    found, files = harvest(symbols)
    print(f"journals: {files}   symbols known: {len(symbols)}   items with Russian wording: {len(found)}")
    for english in sorted(found)[:10]:
        print(f"  {english:32} {found[english]}")
    if args.dry_run:
        return 0

    header = [
        "# Названия предметов, как их печатает сама игра (журнал, поля *_Localised).",
        "# Ключ — английское отображаемое имя, которым оперируют EDDN, Spansh и база приложения.",
        "# Файл собирается tools/i18n/harvest_items.py из журналов этого командира: у другого игрока",
        "# с другой языковой версией игры будут свои значения.",
        "#",
        "# Формат: английский<TAB>русский.",
        "",
    ]
    # Rows already in the file stay: they are either harvested earlier or written by hand for items this
    # commander has not met yet, and a harvested row replaces a hand-written one.
    rows = {}
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as handle:
            for line in handle:
                line = line.rstrip()
                if line and not line.startswith("#") and "	" in line:
                    english, russian = line.split("	", 1)
                    rows[english] = russian
    rows.update(found)
    lines = header + [english + "	" + rows[english] for english in sorted(rows)]
    with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    print(f"wrote {args.out}: {len(rows)} rows ({len(found)} from the journal)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
