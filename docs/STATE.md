# Состояние работы (для новой сессии)

Обновляется после каждой волны. Читается вместо истории переписки.

## Ветка и релиз

- `ru` — база upstream `b8602ca` (0.9.0-beta.4) + перевод; последний релиз
  **v0.9.0-beta.4-ru.3** (подпись нашим ключом, фид `AdmiralMops/EliteNexusRu`).
- Версия в `Cargo.toml` = `0.9.0-beta.4-ru.3`; следующий выпуск — `.4` или `.ru.3.1`.
- Ключ подписи: `%USERPROFILE%\.nexus-update-keys\elite-nexus-update.key` (в git нет).

## Что сделано (кратко)

- слой перевода (`crates/nexus-app/src/i18n.rs`, `nexus-i18n-macros`, `locales/*`),
  кодмод-обёртка, хук фраз журнала в `nexus-model`;
- брендинг Nexus RU, свой фид обновлений, русские README/гайд/FORK/TRANSLATING;
- закрыты волны фидбека ru.2 и ru.3 (см. `docs/feedback-queue.md`).

## Открытое

Смотри `docs/feedback-queue.md` — она источник истины. Сейчас открыты FB-101…113
(статистика, флот, настройки, исследование, аккаунты, колонизация).

## Как работать

```
python tools/i18n/feedback_check.py           # шлюз: открытых 0
python tools/i18n/feedback_scan.py --page X    # скан страницы по скриншоту
cargo check -p nexus-app                       # 3–5 с
cargo test -p nexus-app                        # 388 тестов, ~3 с
powershell -File tools/dev/shot.ps1 -Page X -Out x -Size 1480x920
cargo clippy --workspace --all-targets -- -D warnings
```

Релиз: сборка и публикация — **только по подтверждению**, двумя стопами.
Перед сборкой: `touch locales/*.tsv` (иначе каталог не пересоберётся).

## Остаток (сознательно)

- названия рецептов синтеза (71) — игровые имена;
- имена систем/станций/кораблей — по решению проекта не переводятся.
