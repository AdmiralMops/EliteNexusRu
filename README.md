<p align="center"><img src="site/assets/favicon.svg" width="88" alt="Nexus RU"></p>

# Nexus RU

<p align="center">
  <a href="https://github.com/AdmiralMops/EliteNexusRu/actions/workflows/ci.yml"><img src="https://github.com/AdmiralMops/EliteNexusRu/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/AdmiralMops/EliteNexusRu/releases/latest"><img src="https://img.shields.io/github/v/release/AdmiralMops/EliteNexusRu?label=%D1%80%D0%B5%D0%BB%D0%B8%D0%B7" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/%D0%BB%D0%B8%D1%86%D0%B5%D0%BD%D0%B7%D0%B8%D1%8F-GPL--3.0-blue" alt="GPL-3.0"></a>
</p>

**Бесплатный компаньон для Elite Dangerous с открытым кодом для Windows, Linux и macOS.**

Живая торговля, исследование, экзобиология, инженерия, планирование сборок, флот и авианосцы,
ближайшие войны, маршруты Spansh, оверлей поверх игры, ИИ-напарник, цвета HUD, свет кокпита и
подавление бликов — одно быстрое нативное приложение вместо десятка инструментов и вкладок браузера.

**Это русский перевод [Elite Nexus](https://github.com/uruskan/EliteNexus)** (автор — CMDR Alka Uruskan).
Версия изменена: переведён интерфейс и игровая лексика. Подробности — в [FORK.md](FORK.md).
Оригинальная английская страница: [README.en.md](README.en.md).

## Что это

Nexus RU читает журнал игры по мере игры и собирает вместе то, что командиры обычно держат под рукой
по отдельности: EDDISCOVERY, ED Market Connector, Odyssey Materials Helper, Observatory, Exploration Buddy,
сигналы тревоги и голосовые оповещения, а также сайты, открытые во вкладках (Inara, Spansh, EDSM, EDSY,
Coriolis, EDAstro). Работает с Horizons и Odyssey на Windows 10 и 11, на Linux (игра под Proton или Wine)
и на macOS (игра под NotProton, CrossOver или Whisky).

Это один исполняемый файл: без установки, без аккаунта и без рекламы. Написан на Rust с
GPU-интерфейсом — запускается примерно за секунду, загружает годы истории журнала заметно быстрее и
потребляет малую часть памяти, которую требуют прежние инструменты.

## Возможности

- **Торговля**: поиск товара по галактике, аномальные цены, маршруты рейсов и торговые маршруты.
- **Исследование**: ценные тела, непроданные данные, история систем, кодекс.
- **Экзобиология**: образцы, прогресс, вероятные виды и цены.
- **Инженерия**: планировщик чертежей, материалы по грейдам, инженеры и что они делают.
- **Флот и авианосцы**: ваши корабли, планировщик сборки, где купить, прыжки и услуги авианосца.
- **Бой**: ближайшие войны и зоны конфликта, справка «Как воевать легально».
- **Оверлей и HUD**: цвета HUD, засветка, свет кокпита, оверлей поверх игры.
- **ИИ-напарник**: инструменты для Claude Code, Claude Desktop и других MCP-клиентов.

## Установка

1. Скачайте `EliteNexus-v*-windows-x64.zip` из [релизов](https://github.com/AdmiralMops/EliteNexusRu/releases)
   или соберите сами: `cargo build --release -p nexus-app`.
2. Распакуйте в любую папку и запустите `EliteNexus.exe` — установка не нужна.
3. Журналы игры находятся автоматически; рядом с exe появится папка `nexus-data` с настройками и базой.
4. Русский интерфейс включается сам на русской системе; переключение — «Настройки › Язык».

## Документация

- [Руководство пользователя](docs/USER_GUIDE.ru.md) (на русском)
- [Полное руководство](docs/USER_GUIDE.md) (на английском, дословный оригинал)
- [Архитектура и сборка](docs/ARCHITECTURE.md) (на английском)
- [Что изменено в переводе](FORK.md)
- [Список изменений](CHANGELOG.md)

## Лицензия

GNU GPL, версия 3 или новее, с дополнительными условиями — см. [LICENSE](LICENSE),
[LICENSE-ADDITIONAL-TERMS.md](LICENSE-ADDITIONAL-TERMS.md) и [NAME-POLICY.md](NAME-POLICY.md).
Изменённая версия обязана сообщать, что она изменена, и не выдавать себя за оригинал.
Имя «Elite Nexus» и его иконка принадлежат оригинальному проекту.

Elite Dangerous — торговая марка Frontier Developments plc. Проект неофициальный, с Frontier не связан.

## Благодарности

Nexus RU — перевод проекта одного командира. Спасибо авторам и всем, кто помогал Elite Nexus.

**Спонсоры**

* **[sjgarth](https://github.com/sjgarth)** (Alvarrune на форуме Frontier),
  **[mkulicke](https://github.com/mkulicke)**, **[Joseph-Davila](https://github.com/Joseph-Davila)** и
  **[ejms07](https://github.com/ejms07)** на GitHub Sponsors, а также спонсоры, пожелавшие остаться анонимными.
* **yazcamapp** ([yazcam.com](https://yazcam.com/))
* **NK**
* **NetworX**
* **CMDR Robbed**
* **Fedifensor**
* **Quwartos Grimmbart**
* **Matt**
* **CMDR Suganami**
* **Ollie**
* **CMDR Alter Drac**
* **Turbospark**

  Они купили кофе, как и другие, не назвавшие себя: спасибо и вам.

**Отчёты об ошибках и идеи на GitHub**

* Полные списки — в [английском README](README.en.md#thanks) и в заметках к релизам.
