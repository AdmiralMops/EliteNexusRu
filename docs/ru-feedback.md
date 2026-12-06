# Русский перевод: собранный фидбек

Замечания, найденные на скриншотах после релиза `0.9.0-beta.4-ru.1`. Каждая строка — задача:
страница, что видно, где вероятнее всего рисуется. Закрываем пакетом, когда наберётся достаточно.

Статусы: `new` — не трогали, `fixed` — исправлено, `wip` — в работе.

## Аккаунты и синхронизация (EDSM) — 7 строк

| status | текст на экране | где рисоваться |
|---|---|---|
| new | `Syncing` (чип в заголовке EDSM) | статус синхронизации, скорее всего `status_dot`/`badge` в `pages/accounts.rs` |
| new | `Sends` / `Never sends` (подписи групп чипов) | заголовки групп в той же карточке, `t()` на подписи |
| new | `Saved, encrypted on this PC` (под полем ключа) | footnote карточки ключа |
| new | `Paste a new key to replace it` (hint поля) | `hint_text` поля ввода, `td()` |
| new | `Get your EDSM API key` (ссылка) | `web_link`/`link`, `t()` |
| new | `0 sent` (счётчик) | `counted("{} sent", …)`, плюрализация |
| new | `Syncing` (чип в заголовке Inara) | та же точка, что и у EDSM |

Уже переведено в этом экране: «Синхронизировать журнал с EDSM», «События журнала по мере появления»,
«Груз и материалы», «События, не нужные EDSM», «Полёт экипажем на другом корабле», «Бета и Legacy»,
«История», «Пауза синхронизации» и её пояснение, «Имя командира», «Ключ API», «Сохранить», «Убрать».

## Отложенные задачи (с прошлого фидбека)

| status | задача |
|---|---|
| new | Баннер аварийного завершения: заголовок «Nexus RU didn't close normally last time.» и текст остаются английскими (кнопки «Открыть папку данных» / «Закрыть» — русские). Искать формирование текста уведомления о падении. |
| new | Английский режим: при выбранном English часть текста остаётся русской — имена товаров в «Колонизации» и подобных таблицах (`item()`/каталог применяются безусловно вместо проверки языка). |

## Как это проверять

```
python ~/.dsh/playbook/tools/accept_run.py --pages Accounts --cmd "powershell -NoProfile -File tools/dev/shot.ps1 -Page {page} -Out {out} -Tab sync -Size 1480x920"
```

`-Tab sync` открывает «Аккаунты и синхронизация» со всеми сервисами включёнными и образцовыми состояниями
(из копии, ничего не сохраняется), так что чипы `Syncing` и подписи видны на кадре.

## Колонизация — 5 строк

| status | текст на экране | где рисоваться |
|---|---|---|
| new | `Still to get` (заголовок колонки) | `th`/`th_sort` таблицы склада, `t()` |
| new | `Your ship and your carrier` (заголовок раскрывашки) | `disclosure`/`details` карточки стройки |
| new | «In your ship is your cargo now. On your carrier is your fleet carrier's hold…» (1-й абзац) | тело раскрывашки, `td()` на абзацах |
| new | «The figures beside the progress count each good only up to…» (2-й абзац) | там же |
| new | заголовки колонок «В вашем кор…», «На вашем авиа…» — **обрезаются** | ширина колонок в таблице склада: сократить подписи («В корабле», «На авианосце») или дать колонкам больше места |

Уже по-русски: «Покрывает корабль», «Покрывает авианосец», «Ещё нужно», «Товар», «Доставлено», «Осталось»,
«Оплата / т», примечание «Игра записывает прогресс склада…», названия товаров.

### Вёрстка таблицы склада (тот же экран)

| status | что видно | причина и что делать |
|---|---|---|
| new | `1 578 t`, `12 555 t` в колонке «Still to get» переносятся: число и «t» на разных строках | колонка слишком узкая после перевода заголовка; задать минимум ширины или не переносить единицу |
| new | правые значения «0 t», «25 000 t», «14 133 t» уходят за край карточки | суммарная ширина колонок больше доступной; убрать «t» из этих подписей (единица указана в заголовке) или сократить соседние колонки |
| new | «В вашем кор…», «На вашем авиа…» обрезаны | сократить подписи до «В корабле» / «На авианосце» либо отдать колонкам место |

Проверять на узком кадре: `-Size 1000x760` и `1480x920` — таблица должна помещаться целиком, без переносов чисел.

## Шапка (верхняя панель) — 5 строк

| status | текст на экране | где рисоваться |
|---|---|---|
| new | `Cr` после суммы кредитов | единица рядом с числом в шапке (отдельная подпись, не `money()`) → `t("Cr")`/«кр.» |
| new | `/min` у EDDN-скорости | суффикс частоты: «/мин» |
| new | `Sent 39` | счётчик отправленного: `counted("Sent {}", n)` → «Отправлено {}» |
| new | `Pause uploads` | кнопка паузы выгрузки |
| new | `Live` (зелёный чип) | состояние потока: «В сети»/«Живой поток» (согласовать с чипом `Offline` → «Не в сети») |

Проверять снимком любой страницы при включённом EDDN: шапка есть везде.

## Навигация — 4 строки

| status | текст | где |
|---|---|---|
| new | `Every jump for your Panther Clipper Mk II: its FSD, fuel and cargo…` (описание планировщика) | описание карточки планировщика, `tr!` с именем корабля |
| new | `Looking for something to scan? Plan a tour in … and it shows up here.` — гибрид: ссылки русские, хвост английский | подсказка под карточками, `tr!` |
| new | `The route plotted in the game's galaxy map: plot or clear one there…` | примечание под переключателем |
| new | `Copy the next system to the clipboard after every jump` | подпись переключателя |

## Рынок → Аномальные цены — 4 строки

| status | текст | где |
|---|---|---|
| new | «Stations and carriers buying a commodity… The best 200 are listed.» (вводная строка) | `results_note`, `tr!` |
| new | `Docking unknown` (бейдж станции) | статус причала на карточке станции |
| new | `Open` (зелёный чип) | состояние рынка, рядом с `Docking unknown` |
| new | имена товаров `Titan Drive Compo…`, `Occupied Escape…`, `AI Relics` | `item()` в таблице аномальных цен (третья таблица без хука) |

## Добыча → Сессии и места — 3 строки

| status | текст | где |
|---|---|---|
| new | `Where to mine (Rhino)` (вкладка) | подпись вкладки, `t()` |
| new | `Previous sessions` / `The last ten, newest first.` | заголовок и подпись панели сессий |
| new | `Place not recorded` | ячейка «Где», когда места нет в журнале |

## Авианосец — 9 строк и 2 единицы

| status | текст | где |
|---|---|---|
| new | `30.5 ly from you (you're in Wregoe GT-Z c13-10). Last known position, 6 мин назад.` — гибрид | строка местоположения, `tr!` на каждой части |
| new | `Docking: squadron and friends` | чип доступа |
| new | `From carrier management, 13 ч 35 мин назад.` — гибрид | подпись источника, `tr!` |
| new | `No jump scheduled` + описание | карточка прыжка |
| new | `Spansh plans the route, on Navigation.` | подвал карточки прыжка |
| new | `≈ 18 weeks` / `Covered for` | блок финансов, длительность «≈ 18 недель» |
| new | `0% of the balance` | подпись доли |
| new | `The journal doesn't record the upkeep: Covered for estimates it…` | сноска финансов |
| new | `25 000 t in all`, `Cargo`, `100%` | блок «Пространство» |
| new | `t`, `ly` как отдельные числа в метриках (`926 t`, `500 ly`, `25 000 t`) | единицы рядом с числами в метриках — в игре «т», «св. лет»; либо оставить, либо провести через `tr!` |

## Статистика → Активность — 5 строк и 1 формат даты

| status | текст | где |
|---|---|---|
| new | `90 days` (период) | строка периодов, `t()`/`tr!` |
| new | `Everything below is for the last 30 days: 7 ноя to 6 дек 2026` — гибрид | подпись периода, `tr!` |
| new | `56 times the 30 days before`, `32 times the 30 days before` | подписи под суммами, `tr!` |
| new | `44 sessions over 30 days` | там же |
| new | `91 h 46 m` (пробелы в длительности) | формат длительности: «91 ч 46 мин» |
| new | `07 Nov`, `14 Nov`, `22 Nov`, `29 Nov`, `06 Dec` (ось X графика) | формат дат на оси не переведён — прогнать через `localise_date`/`DATE_WORDS` |

## Статистика → Активность: вёрстка карточки «Баланс»

| status | что видно | что делать |
|---|---|---|
| new | заголовок «Баланс» переносится и обрезается («Бала нс»), подпись «Your credits over the period, a step at each change» идёт **вертикально по букве** | колонка карточки стала слишком узкой; подписи сократить («Баланс», «Кредиты по периодам»), задать минимальную ширину |
| new | `Chart` / `Table` | сегменты не переведены — добавить строки |

## Четвёртая партия (скриншоты 0.9.0-beta.4-ru.1)

### Приветствие — 4
- `Welcome to Elite Nexus` (заголовок листа)
- `o7 CMDR …, Here's what Elite Nexus found.` (подзаголовок, склейка)
- `And your carrier` (подпись чипа)
- `A few choices to start with` (заголовок блока)

### Карточка поддержки — 4
- `Elite Nexus is free, and stays free` (заголовок)
- два абзаца («I never started it to earn money…», «It also buys what I can't test yet…»)
- `Sponsor on GitHub` / `Buy me a coffee` (кнопки: «Спонсировать на GitHub» уже есть — проверить)
- подвал «Shown at every start. A later version will skip it for supporters…»

### Сайдбар и шапка — 2
- `Offline` (статус под ником) — рядом с русским «в игре …» строкой
- `Supercruise in …` (шапка: фаза полёта + система) — второй раз на экране

### Баннер обновления — 2
- «Вышла версия … You have … Update downloads it, checks it, and puts it in place when you close Elite Nexus…» — гибрид
- карточка «Что нового»: `What's new in 0.9.0-beta.4-ru.1` и `From the changelog, for every version since 0.9.0-beta.4-ru.`

### Чейнджлог — 1 (баг данных)
- заголовок версии в «Что нового» показывает литерал `YYYY-MM-DD` вместо даты: в `CHANGELOG.md` запись `## [0.9.0-beta.4-ru.1] - YYYY-MM-DD` — заменить на `2026-12-06`

### Панель — 3
- `1 engineered module` в чипах корабля («Большая площадка · 1 engineered module»)
- `Unsold cartographic data`, `Unsold exobiology` (строки карточки «Текущая система»)
- `Docked at KBL-96Q` в колонке журнала «Где» (правая колонка Activity)

### Спросить — 4
- `Ask Elite Nexus` + описание («An AI co-pilot that knows your ship…»)
- `Connect once`
- `Paste it here`
- сноска `Your key stays encrypted on this PC. On Google's free tier…`

### Навигация — 12
- `From`, `To`, `Routing`, `Jump range`, `Efficiency`, `Neutron boost`, `Fuel reserve`, `Options`
- описания планировщиков «Every jump for your Panther Clipper…» и «Routes through neutron stars…»
- `Looking for something to scan? Plan a tour in … and it shows up here.`
- `Copy the next system to the clipboard after every jump`
- `Route data © Spansh (spansh.co.uk)`
- «Plans THE ESCORT MISSION's jumps with its tritium … (2 дн. назад).» (гибрид)
- карточка авианосца: «You're in Pleiades Sector CG-X c1-4 too. Last known position, 6 ч 7 мин назад. No jump scheduled.» (гибрид), «From carrier management, 2 дн. назад.»

### Исследование — 8
- подзаголовок `375 systems explored · 2 with unsold data, 56 тыс.`
- `You're here`
- `118 741 Cr, estimated from your scans`
- `33 из 33 · all found`
- `56 тыс. unsold in 2 systems`
- `if mapped` (в карточке «Самое ценное»)
- `Planets at what they pay once mapped`
- `Search` (кнопка) и описание тура («A tour of systems with bodies worth scanning…»)

### Экзобиология — 4
- `Exobiologist: Geneticist` (подзаголовок: вид ранга + значение)
- `1 body in … 3 signals in all` (подзаголовок панели сигналов)
- `Icy body`, `Thin argon` (тип тела и атмосфера — данные, но пользователь просит перевести)
- чипы родов/видов — латинские имена оставить (согласовано)

### Рынок — 6
- `0 results in 1.3 ms` / `200 results in 7.4 ms` / `4 stations in 1.1 ms` (счётчики с единицами)
- «Не учтено, потому что farther than 100 ly.» (гибрид)
- вводная строка «Stations and carriers buying a commodity…» (Аномальные цены)
- «Every station with a Raw material trader … from you.» (Услуги, гибрид)
- экономика станций `Refinery`, `Extraction` (Услуги)
- сноска услуг «The 25 nearest stations with a Raw material trader…»
- раскрывашка «Как срабатывают оповещения»: «An alert fires at most once per station an hour…»
- `Add alert` (кнопка)
- гибрид «… рынка within 50 ly, который buys его с этими фильтрами.»

### Выпадающие списки товаров — 2
- подсказки в «Найти товар», «Закупка», «Оповещения»: `Chemicals`, `Helium`, `Helium-3`, `Hydrogen Fuel`, `Hydrogen Peroxide`, `Liquid oxygen`, `Mineral Oil`, `Nerve Agents`, `Pesticides`, `Rockforth Fertiliser`, `Surface Stabilisers`, `Synthetic Reagents`, `Water`, `Consumer Items`, `Clothing`, `Consumer Technology`, `Domestic Appliances`
- плейсхолдер `A commodity: Cobalt...`

## Пятая партия (17 скриншотов)

### Оповещения и Станция
- «Сейчас нет рынка within 50 ly, который buys его с этими фильтрами.» — гибрид
- `Add alert` (кнопка)
- `Markets` (заголовок панели), `Last market you opened`, `In Pleiades Sector CG-X c1-4`
- `L pad` (тег площадки)
- `The market, read again every ten seconds…` (примечание)
- `1 of 8 open` (счётчик)
- элементы списка станций: `Surface Station · no market in t…`, `Planetary Construction Depot…`, `Planetary Outpost · no market i…`, `Without a known market` — типы и хвосты не переведены
- чип «Стыковка неизвестна» + английский хвост `no market in the database`

### База и поток
- `By kind of message` (заголовок)
- `551 market reports stored this session, 23 older than what was already known.`
- последние сообщения (правая колонка): `Scan … B Belt Cluster 1`, `Barycentre scanned in …`, `All 3 bodies found in …` — **текст событий журнала не переводится** (это фразы модели, не UI)

### Добыча → Горячие точки
- `Find hotspots` (кнопка)
- описание пустого состояния («Pick a commodity and press Find hotspots…»)
- раскрывашка «Откуда эти горячие точки»: «Hotspots come from Elite Nexus's own database on this PC, not Spansh…»

### Настройки
- «Озвучивать это»: карточки `Exploration`, `Exobiology`, `Navigation`, `Combat`, `Mining`, `Missions`, `Trade`, `Commander` и подписи `4 of 4 on, 1 silenced by priority`
- `How Speak these and Speak from priority go together`
- `Claude Code` / `Claude Desktop` (имена продуктов — оставить), но сноска «The agent starts Elite Nexus' own program with --mcp…» — перевести
- «Боковая панель»: `The arrow on the sidebar's edge switches between page names and icons only…`

### Аккаунты
- `Sends` / `Never sends` (подписи групп, обе карточки)
- `Get your EDSM API key` / `Get your Inara API key`
- `Frontier Companion API` + описание (`Fleet-carrier market, crew and remote shipyard data…`)
- счётчики `30 809 received`, `5 694 updates stored`

### HUD и кокпит
- `Standard orange` (заголовок темы), `Pick a theme or adjust the colours, then apply them here.`
- легенда: `HUD orange`, `Hostile red`, `Friendly green`, `Highlight blue`, `White`
- три абзаца: «The main menu and the store's ship previews…», «It doesn't touch the cockpit's own lighting…», «The game reads it only at launch…»

### Привязки (крупный блок)
- весь контекст `Ship`
- имена действий: `Roll Left/Right`, `Thrust Left/Right/Up/Down`, `Increase/Decrease Throttle`, `Set Speed to 0%`, `Toggle Flight Assist`, `Engine Boost`, `Toggle Frame Shift Drive`, `Supercruise`, `Hyperspace Jump`
- описания `Flight rotation/thrust/throttle/miscellaneous`
→ в beta.4 страничные хуки привязок не перенесены (в beta.1 они были)

### Статистика (много)
- вводная строка «Your whole career, as the game counts it…»
- заметки плиток: `About 29,1 млн an hour, by the game's totals`, `1727 jumps · 55.4 ly a jump`, `Farthest 22 889 ly from where you started`
- легенды: `Exobiology data`, `Trade`, `Combat bonds`, `Bounties`, `Mining`, `Outfitting`, `Ships`, `Rebuys`, `Crew wages`, `Repairs`
- `Nothing counted yet for CQC.`
- карточки активности: `Elite · 82%`, `Combat rank`, `Mercenary rank`, `Defenceless · 0%`, `Ranger · 47%`, `Geneticist · 0%`
- `Who you carried most`, `Refugees`, `Owned`, `3 suits · 4 hand weapons`, `Ships lost and bought back`, `Material trades`, `74 · 8 598 materials`, `Rolls by grade`, `Grade 1…5`, `Encounters`, `Last encounter`
- блок рекордов: `Records and milestones`, `The game's own records`, `From your journals, so only since 7 ноя 2026`, `The next round number on your main counters, nearest first`, `Light years jumped`, `Best day`, `Biggest single payment`, `Longest jump`, `Most jumps in a day`, `Longest session`, `3 suits · 4 hand weapons`

### Журнал
- вводная строка «What happened in the game, newest first…», `300 lines`
- колонка «Где»: `Docked at KBL-96Q` (фраза модели без перевода)

### Бой
- подзаголовок: `Combat rank: Expert`
- `Seen in your scans here` (метка)
- строка результатов: «Wars and civil wars within 100 ly — сообщено the last 3 days, сначала ближайшие.»
- `1 fight in 1 system`
- заголовок `Sides and days won`
- кнопка **«ожить маршрут»** — обрезанный текст вместо «Проложить маршрут»
- раскрывашка «Откуда эти отчёты» (длинный абзац)
- справка «Как воевать легально»: баннер-предупреждение (гибрид), все карточки и пункты — английские; «Шаг 1 из 4» подпись переведена, текст шагов нет; `Your first conflict zone`, `Staying out of trouble`, `What makes you wanted`, `Notoriety`, `The detention centre`, `Other players`, `Operations`, `Powerplay`, `Combat missions`, `Thargoids`, `Anarchy systems`, `Wanted ships`, `Conflict zones`

## Шестая партия (7 скриншотов) — есть сломанное

### 🔴 В шапке печатается сам плейсхолдер (баг, высокий приоритет)

| экран | что видно | причина |
|---|---|---|
| Флот | `{} кораблей` вместо числа | строка каталога `{} кораблей` подставляется без аргумента: код берёт перевод из `t()`/`td()` вместо `counted()`/`tr!` |
| Инженерия | `{} инженеров открыто` | то же для `{} инженеров открыто` |

Проверить все заголовки, где раньше был `counted("{} …")`: Флот, Инженерия, Миссии (`0 active`), Статистика.

### Миссии
- `0 active` (подзаголовок шапки)
- `The newest 40 of 56, newest first` (подпись под заголовком «Недавние миссии»)
- `no reward` (колонка «Оплата»)

### Инженерия → Планировщик
- выпадающий список модулей английский: `Abrasion Blaster`, `Armour`, `Auto Field-Maintenance Unit`, `Beam Laser`, `Burst Laser`, `Cannon`, `Cargo Rack`, `Chaff Launcher`, `Collector Limpet Controller`, `Detailed Surface Scanner` — `module_name` не применён в `select`

### Инженерия → Материалы
- заголовок `Every material of each kind by grade, against the most you can hold of it: 300 at G1 down to 100 at G5.`
- `147 materials`
- `2 332 held · 1 near or at the cap`, `7 300 held · 12 near or at the cap`
- грейды `G1 · Very Common`, `G2 · Common`, `G3 · Standard`
- статусы `Full · 300`, `Near cap · 285`
- **имена материалов**: `Carbon`, `Iron`, `Lead`, `Nickel`, `Phosphorus`, `Rhenium`, `Sulphur`, `Arsenic`, `Chromium`, `Germanium`, `Manganese`, `Vanadium`, `Zinc`, `Zirconium`, `Boron`, `Cadmium`, `Mercury`, `Molybdenum`, `Niobium`, `Tin`, `Tungsten` и все произведённые/зашифрованные — `item()` не применён в списках

### Инженерия → Инженеры
- статусы `Unlocked · G5`, `Invited`, `Known`
- `Works on`, `Unlock`
- требования: `Provide 50 units of Lavian Brandy.`, `Mine 10 units of Osmium.`, `Gain Friendly status with Alliance…`, `Travel 100 light years in Apex Interstellar Transport shuttles.`

### Инженерия → Синтез
- вводная строка `Each family's recipes at the synthesis menu, against the materials you hold.`
- `Basic` / `Standard` / `Premium` и эффекты `+50% Repair Speed`, `+100% Repair Speed`, `+5% Damage Boost`, `+10% Damage Boost`, `50% Refill`, `100% Refill`
- имена материалов в чипах (`Vanadium 54/3`, `Iron 143/3`, `Compact Composites 221/1`…)

