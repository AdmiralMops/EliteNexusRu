# tools/i18n

The translation's tooling: what the interface draws, whether the catalog is sound, and how much is left.

```powershell
python tools/i18n/extract.py            # -> target/i18n/strings.jsonl (the work list, never committed)
python tools/i18n/extract.py --stats    # the same table, nothing written
python tools/i18n/validate.py           # the catalog's own rows
python tools/i18n/validate.py --coverage # ... and how many interface strings are still English
python tools/i18n/worklist.py pages/fleet.rs # one file's remaining strings
python tools/i18n/harvest_items.py     # item names from the game's journals -> locales/items-ru.tsv
python tools/i18n/feedback_inbox.py    # читает feedback/inbox/ и дописывает пункты в очередь
```

`extract.py` reads the sources as text (comments, character literals, raw strings and `#[cfg(test)]` blocks are
skipped) and keeps only the literals a commander can see: those passed to a drawing function (`ui.label`,
`widgets::card`, `g.row`, … — the list is `TEXT_FNS` in `common.py`). Everything else is a key, a JSON field, a
log line or a test datum, and stays English.

`validate.py` refuses a row that would break at run time: a dropped or added `{}`, an empty side, a duplicate
English key, a Russian side that is just the English one, or one so much longer that it would wrap on the
1000-px layout. `--coverage` counts what is left and names rows that no longer match any literal (typos, or
text that was reworded in English and needs its key updated).

## Adding a language

1. `locales/<code>.tsv`, same two columns; the loader in `crates/nexus-app/src/i18n.rs` reads the row set for
   `ru` today, and a second language means a second catalog and a `Language` variant.
2. `Language::native_name`, `Language::from_code` and the Settings card get the new name.

## What is never translated

The game's own names and words (systems, stations, ships, modules, commodities, engineers) and every string that
is also a key: journal symbols, EDDN/Spansh fields, page and tab ids, deep-link parameters, JSON, logs, and the
AI agents' tool descriptions. Game *categories* (states, economies, governments, ranks, blueprints) are
translated at the point of drawing, from `locales/terms-ru.tsv`, keyed by the English display name.
