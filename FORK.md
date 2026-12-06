# Nexus RU — русский перевод Elite Nexus

**Nexus RU** — это изменённая версия [Elite Nexus](https://github.com/uruskan/EliteNexus)
(автор — CMDR Alka Uruskan), переведённая на русский язык.

## Что изменено относительно оригинальной версии

- Переведён интерфейс программы: все страницы, подсказки, пустые состояния, справка
  («Как воевать легально»), тексты диалогов и уведомлений.
- Добавлен слой локализации: `crates/nexus-app/src/i18n.rs` (каталог строк),
  макрос `tr!` (`crates/nexus-i18n-macros`), каталоги `locales/ru.tsv` и
  `locales/items-ru.tsv`.
- Русские названия игровых сущностей, которые в игре локализованы: товары, материалы,
  модули кораблей, типы станций, ранги, состояния систем, экономики. Источник —
  поля `*_Localised` журналов игры и открытые справочники; имена систем, станций,
  кораблей и латинские названия организмов остаются как в игре.
- Хук локализации в модели (`nexus-model`): строки журнала событий (стыковка, прыжки,
  сканы, рынок) собираются на языке интерфейса.
- Русские склонения, числа с пробелами, кредиты («млрд/млн/тыс.»), даты, относительное
  время и единицы измерения.
- Проверка обновлений направлена на этот репозиторий, а не на upstream.

Дата изменений: декабрь 2026. Версии соответствуют upstream (0.9.0-beta.1).

## Лицензия и имя

Программа распространяется под GNU GPL v3 с дополнительными условиями
(`LICENSE`, `LICENSE-ADDITIONAL-TERMS.md`). Изменённая версия обязана сообщать, что она
изменена, и не выдаваться за оригинал. Имя и иконка «Elite Nexus» принадлежат
оригинальному проекту (`NAME-POLICY.md`), поэтому здесь используется своё имя
**Nexus RU** и своя иконка; строка «основано на Elite Nexus (CMDR Alka Uruskan)»
указана на странице «О программе».

Исходный код этой версии: <https://github.com/AdmiralMops/EliteNexusRu>.

Elite Dangerous — торговая марка Frontier Developments plc. Проект неофициальный.

## Подпись обновлений

Fork использует собственный ключ minisign: публичная часть — `crates/nexus-update/src/minisign.pub`
(отпечаток `FA0ACA4A8069B8C9`), секретная — **вне репозитория**, в `%USERPROFILE%\.nexus-update-keys\elite-nexus-update.key`.
Секретный ключ нельзя публиковать и нельзя терять: новая пара ключей означает, что уже выпущенные
версии откажутся принимать новые релизы.

Выпуск релиза:

```powershell
# 1. собрать архив и положить в outcopy dist\EliteNexus-v0.9.0-beta.1-windows-x64.zip out# 2. манифест и подпись
cargo run -p nexus-update --example update_sign -- manifest out v0.9.0-beta.1 2026-12-06
$env:UPDATE_SIGNING_KEY = Get-Content "$env:USERPROFILE\.nexus-update-keys\elite-nexus-update.key" -Raw
cargo run -p nexus-update --example update_sign -- sign out/update.json
cargo run -p nexus-update --example update_sign -- verify out/update.json
# 3. к релизу прикладываются: архив, update.json, update.json.minisig
```

## Синхронизация с upstream

Раз в сутки GitHub Actions (`.github/workflows/upstream.yml`) сверяет нашу ветку с коммитом
`uruskan/EliteNexus`, записанным в `.github/upstream-baseline`, и открывает issue, если автор ушёл
вперёд. Само слияние не автоматическое — это отдельная работа:

1. **Забрать upstream:** `git fetch https://github.com/uruskan/EliteNexus.git main`.
2. **Найти базу:** коммит из `.github/upstream-baseline` — то, что уже перенесено.
3. **Оценить объём:** `git diff --stat <base> FETCH_HEAD` и список новых строк для перевода.
4. **Перенести перевод:** взять новый код как основу, наложить `crates/nexus-app/src/i18n.rs`,
   `crates/nexus-i18n-macros`, `locales/`, `tools/i18n/`, прогнать обёртку (`wrap.py`) и слить
   каталоги по ключам: старые переводы переносятся сами, новые строки идут в перевод.
5. **Переприменить ручные места** по `docs/TRANSLATING.md` (хук модели, помощники виджетов,
   функции страниц).
6. **Проверить и выпустить:** `cargo test --workspace`, CI, сборка, манифест с подписью,
   новый релиз (`0.9.0-beta.2-ru` и далее).
7. **Обновить базу:** записать новый SHA upstream в `.github/upstream-baseline` — тогда issue
   про эти коммиты больше не откроется.
