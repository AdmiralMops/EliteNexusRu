//! The language of the interface: English as written in the code, and Russian from `locales/ru.tsv`.
//!
//! Every string a commander reads goes through [`t`], keyed by its English text. A string with no Russian
//! row stays English, so a half-finished translation shows English where it is missing rather than keys or
//! blanks, and a translation can land page by page.
//!
//! The catalog is compiled in (`include_str!`), so a translation ships inside the executable and needs no
//! files beside it. Counted words take their Russian plural form through [`tn`] (Russian needs three forms
//! where English usually has one), and the form is chosen by the number, not by the string.

use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::sync::atomic::{AtomicU8, Ordering};
use std::sync::OnceLock;

/// The language the interface is drawn in.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Language {
    /// As written in the code.
    #[default]
    English,
    /// Russian, from `locales/ru.tsv`.
    Russian,
}

impl Language {
    /// The language's own name, for the switch: a commander looking for Russian looks for «Русский», not
    /// for the word in whatever language the app happens to be in.
    pub fn native_name(self) -> &'static str {
        match self {
            Language::English => "English",
            Language::Russian => "Русский",
        }
    }

    /// The language for a command-line code: `--language ru` in any case, `en` for English.
    pub fn from_code(code: &str) -> Option<Language> {
        match code.trim().to_lowercase().as_str() {
            "ru" | "ru-ru" => Some(Language::Russian),
            "en" | "en-us" | "en-gb" => Some(Language::English),
            _ => None,
        }
    }

    /// The language the system is set to, for a commander who has not chosen one: Russian Windows and a
    /// Russian `LANG` mean Russian, everything else English.
    pub fn system() -> Language {
        if system_is_russian() { Language::Russian } else { Language::English }
    }
}

#[cfg(windows)]
fn system_is_russian() -> bool {
    // GetUserDefaultUILanguage returns a Windows LANGID: the primary language in its low ten bits,
    // MAKELANGID(LANG_RUSSIAN, ...) is 0x04_19.
    const LANG_RUSSIAN: u16 = 0x19;
    // SAFETY: a pure query of a per-session setting; the call takes no arguments and owns no memory.
    let langid = unsafe { windows_sys::Win32::Globalization::GetUserDefaultUILanguage() };
    langid & 0x3ff == LANG_RUSSIAN
}

#[cfg(not(windows))]
fn system_is_russian() -> bool {
    // The POSIX locale variables, most specific first; `ru_RU.UTF-8`, `ru-UA`, `russian`.
    const VARS: [&str; 3] = ["LC_ALL", "LC_MESSAGES", "LANG"];
    VARS.iter()
        .filter_map(|var| std::env::var(var).ok())
        .find(|value| !value.trim().is_empty())
        .is_some_and(|value| value.trim().to_lowercase().starts_with("ru"))
}

/// 0 = English, 1 = Russian: one relaxed load per drawn string, which is nothing beside laying it out.
static CURRENT: AtomicU8 = AtomicU8::new(0);

/// A language forced by `--language` on the command line: screenshot runs pass `ru` to check the Russian
/// layout without touching the commander's settings.
static OVERRIDE: OnceLock<Language> = OnceLock::new();

/// Whether the interface is being drawn in Russian: the flag `tr!`'s generated branches ask.
pub fn is_russian() -> bool {
    current() == Language::Russian
}

/// The language being drawn in.
pub fn current() -> Language {
    if CURRENT.load(Ordering::Relaxed) == 1 { Language::Russian } else { Language::English }
}

/// Draws the interface in `language` from the next frame on, unless `--language` overrode it.
const WEEKDAYS: [(&str, &str); 7] = [
    ("Monday", "понедельник"),
    ("Tuesday", "вторник"),
    ("Wednesday", "среда"),
    ("Thursday", "четверг"),
    ("Friday", "пятница"),
    ("Saturday", "суббота"),
    ("Sunday", "воскресенье"),
];

const MONTHS: [(&str, &str); 12] = [
    ("January", "января"),
    ("February", "февраля"),
    ("March", "марта"),
    ("April", "апреля"),
    ("May", "мая"),
    ("June", "июня"),
    ("July", "июля"),
    ("August", "августа"),
    ("September", "сентября"),
    ("October", "октября"),
    ("November", "ноября"),
    ("December", "декабря"),
];

const MODULE_WORDS: [(&str, &str); 38] = [
    ("Advanced Planetary Approach Suite", "Продвинутый планетарный посадочный комплекс"),
    ("Planetary Approach Suite", "Планетарный посадочный комплекс"),
    ("Guardian Hybrid Power Plant", "Гибридная энергоустановка Стражей"),
    ("Guardian FSD Booster", "Усилитель ПСД Стражей"),
    ("Mk II Vessel Hangar", "Ангар корабля Mk II"),
    ("Vessel Hangar", "Ангар корабля"),
    ("Fighter Hangar", "Ангар истребителей"),
    ("Cargo Hatch", "Грузовой люк"),
    ("Cargo slot", "Грузовой слот"),
    ("Sensors", "Сенсоры"),
    ("Optional", "Опциональный"),
    ("(size", "(размер"),
    ("Frame Shift Drive Interdictor", "Перехватчик ПСД"),
    ("Frame Shift Wake Scanner", "Сканер следа прыжка"),
    ("Frame Shift Drive", "Прыжковый двигатель"),
    ("Detailed Surface Scanner", "Детальный сканер поверхности"),
    ("Auto Field-Maintenance Unit", "Автоматический ремонтный блок"),
    ("Hull Reinforcement Package", "Набор для усиления корпуса"),
    ("Module Reinforcement Package", "Набор для усиления модулей"),
    ("Shield Cell Bank", "Банк щитовых ячеек"),
    ("Shield Generator", "Генератор щита"),
    ("Power Distributor", "Распределитель питания"),
    ("Power Plant", "Энергоустановка"),
    ("Life Support", "Жизнеобеспечение"),
    ("Fuel Tank", "Топливный бак"),
    ("Fuel Scoop", "Топливозаборник"),
    ("Cargo Rack", "Грузовой отсек"),
    ("Sensor", "Сенсор"),
    ("Thrusters", "Двигатели"),
    ("Bulkheads", "Силовой набор"),
    ("Lightweight Alloy", "Лёгкий сплав"),
    ("Multi-cannon", "Многоствольная пушка"),
    ("Beam Laser", "Лучевой лазер"),
    ("Burst Laser", "Импульсный лазер"),
    ("Pulse Laser", "Пульсовой лазер"),
    ("Mining Laser", "Добывающий лазер"),
    ("Abrasion Blaster", "Абразивный бластер"),
    ("Refinery", "Обогатитель"),
];

/// A module's name in the interface's language: "7A Прыжковый двигатель (SCO)" from "7A Frame Shift Drive (SCO)".
pub fn module_name(english: &str) -> String {
    if !is_russian() {
        return english.to_string();
    }
    if let Some(row) = items().get(english) {
        return (*row).to_string();
    }
    let mut out = english.to_string();
    for (en, ru) in MODULE_WORDS {
        if out.contains(en) {
            out = out.replace(en, ru);
        }
    }
    out
}

/// A chrono date written in English ("Thursday 3 December") in the interface's language.
pub fn date_words(english: &str) -> String {
    let mut out = english.to_string();
    if !is_russian() {
        return out;
    }
    for (en, ru) in WEEKDAYS.iter().chain(MONTHS.iter()) {
        if out.contains(en) {
            out = out.replace(en, ru);
        }
    }
    out
}

/// Teaches the journal feed the few sentences the model builds itself (docked, jumps, location).
fn install_phrases() {
    nexus_model::state::locale::set(|before, system, after| {
        if !is_russian() {
            return None;
        }
        if let Some(rest) = before.strip_prefix("Docked at ")
            && let Some(station) = rest.strip_suffix(" in ")
        {
            return Some(format!("Стыковка: {station} · {system}"));
        }
        if let Some(rest) = before.strip_prefix("Undocked from ")
            && let Some(station) = rest.strip_suffix(" in ")
        {
            return Some(format!("Отстыковка от {station} · {system}"));
        }
        if let Some(rest) = before.strip_prefix("Docked at ") {
            return Some(format!("На стоянке: {rest}"));
        }
        if before == "Carrier jumped to " {
            return Some(format!("Авианосец прыгнул в {system}"));
        }
        if let Some(rest) = before.strip_prefix("Docking granted: ") {
            return Some(format!("Стыковка разрешена: {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Docking denied at ") {
            if let Some((station, reason)) = rest.split_once(": ") {
                return Some(format!("Стыковка отклонена: {station}: {}", td(reason)));
            }
            return Some(format!("Стыковка отклонена: {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Jumped ")
            && let Some((dist, _)) = rest.split_once(" ly to ")
        {
            return Some(format!("Прыжок {dist} св. лет в {system}{after}"));
        }
        if let Some(rest) = before.strip_prefix("Undocked from ") {
            return Some(format!("Отстыковка от {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Interdicted by ") {
            return Some(format!("Вас перехватил {rest}"));
        }
        if let Some(rest) = before.strip_prefix("New codex entry: ") {
            return Some(format!("Новая запись кодекса: {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Logged in") {
            return Some(format!("Вход в игру{rest}"));
        }
        if let Some(rest) = before.strip_prefix("Ship destroyed") {
            return Some(format!("Корабль уничтожен{rest}"));
        }
        if let Some(rest) = before.strip_prefix("Honk: ")
            && let Some((bodies, signals)) = rest.split_once(", ")
        {
            let bodies = bodies.split(' ').next().unwrap_or(bodies);
            let signals = signals.split(' ').next().unwrap_or(signals);
            return Some(format!("Зондирование: тел {bodies}, сигналов без тел {signals}"));
        }
        if let Some(rest) = before.strip_prefix("Mapped ")
            && let Some((name, probes)) = rest.split_once(" with ")
        {
            let probes = probes.split(' ').next().unwrap_or(probes);
            return Some(format!("Нанесено {name}: зондов {probes}"));
        }
        if let Some((kind, name)) = before.split_once(" rank: ") {
            return Some(format!("{}: {}", td(kind), td(name)));
        }
        if let Some(rest) = before.strip_prefix("Sold cartographic data: ") {
            return Some(format!("Проданы картографические данные: {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Sample ") {
            return Some(format!("Образец {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Delivered ")
            && let Some(tons) = rest.strip_suffix(" to construction")
        {
            return Some(format!("Доставлено {tons} на стройку"));
        }
        if let Some(rest) = before.strip_prefix("Sold ")
            && let Some((what, price)) = rest.rsplit_once(" for ")
        {
            return Some(format!("Продано {what} за {price}"));
        }
        if let Some(rest) = before.strip_prefix("Accepted: ") {
            return Some(format!("Принято: {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Completed: ") {
            return Some(format!("Выполнено: {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Bought ") {
            return Some(format!("Куплено: {rest}"));
        }
        if let Some(rest) = before.strip_prefix("Sold ") {
            return Some(format!("Продано: {rest}"));
        }
        let exact = td(before);
        if exact != before {
            return Some(exact.to_string());
        }
        if before == "Game closed" {
            return Some("Игра закрыта".to_string());
        }
        if before == "In " {
            return Some(format!("В {system}{after}"));
        }
        None
    });
}

pub fn set(language: Language) {
    let language = OVERRIDE.get().copied().unwrap_or(language);
    store(language);
}

/// The one place the language is written down: the flag, and the number format that goes with it.
fn store(language: Language) {
    install_phrases();
    CURRENT.store(u8::from(language == Language::Russian), Ordering::Relaxed);
    // Russian groups thousands with a space: 51 294, not 51,294.
    nexus_data::names::set_group_separator(if language == Language::Russian { ' ' } else { ',' });
}

/// Forgets the commander's choice for this run: `--language` wins over settings, so a screenshot of the
/// Russian interface exists whatever settings.json says.
pub fn force(language: Language) {
    let _ = OVERRIDE.set(language);
    store(language);
}

/// The Russian rows, compiled in: `English<TAB>Russian`, one to a line. `#` starts a comment; a
/// `#plural` line carries the three Russian forms of a counted word (`{} jump`, one, few, many).
const CATALOG: &str = include_str!("../../../locales/ru.tsv");

/// The parsed catalog: plain rows by their English text, plural rows by their English template.
struct Rows {
    plain: HashMap<&'static str, &'static str>,
    plural: HashMap<&'static str, [&'static str; 3]>,
}

fn rows() -> &'static Rows {
    static ROWS: OnceLock<Rows> = OnceLock::new();
    ROWS.get_or_init(|| {
        let mut rows = Rows { plain: HashMap::new(), plural: HashMap::new() };
        for line in CATALOG.lines() {
            let line = line.strip_suffix('\r').unwrap_or(line);
            if line.trim().is_empty() || (line.starts_with('#') && !line.starts_with("#plural\t")) {
                continue;
            }
            if let Some(rest) = line.strip_prefix("#plural\t") {
                let mut parts = rest.split('\t');
                if let (Some(english), Some(one), Some(few), Some(many)) =
                    (parts.next(), parts.next(), parts.next(), parts.next())
                    && !english.is_empty() && !one.is_empty() && !few.is_empty() && !many.is_empty()
                {
                    rows.plural.insert(english, [one, few, many]);
                }
                continue;
            }
            if let Some((english, russian)) = line.split_once('\t')
                && !english.is_empty() && !russian.is_empty()
            {
                rows.plain.insert(english, russian);
            }
        }
        rows
    })
}

/// The Russian text for an English one that is not a compile-time constant: a table of labels assembled at run
/// time, a page's `const` tabs. Returned borrowed from `english` itself when the catalog has no row.
pub fn td(english: &str) -> &str {
    if is_russian() {
        if let Some(row) = rows().plain.get(english).copied() {
            return row;
        }
        // A label that is an item's name ("Gold" in a card's title) comes from the items table.
        if let Some(row) = items().get(english).copied() {
            return row;
        }
    }
    english
}

/// English month and day names that a date format leaves behind, and the Russian forms a Russian date needs:
/// months in the genitive (`4 декабря`), weekdays as they read in a sentence.
const DATE_WORDS: [(&str, &str); 38] = [
    ("January", "января"), ("February", "февраля"), ("March", "марта"), ("April", "апреля"),
    ("May", "мая"), ("June", "июня"), ("July", "июля"), ("August", "августа"),
    ("September", "сентября"), ("October", "октября"), ("November", "ноября"), ("December", "декабря"),
    ("Jan", "янв"), ("Feb", "фев"), ("Mar", "мар"), ("Apr", "апр"), ("May", "май"), ("Jun", "июн"),
    ("Jul", "июл"), ("Aug", "авг"), ("Sep", "сен"), ("Oct", "окт"), ("Nov", "ноя"), ("Dec", "дек"),
    ("Monday", "понедельник"), ("Tuesday", "вторник"), ("Wednesday", "среда"), ("Thursday", "четверг"),
    ("Friday", "пятница"), ("Saturday", "суббота"), ("Sunday", "воскресенье"),
    ("Mon", "пн"), ("Tue", "вт"), ("Wed", "ср"), ("Thu", "чт"), ("Fri", "пт"), ("Sat", "сб"), ("Sun", "вс"),
];

/// A formatted date in Russian: the month and day names chrono leaves in English, rewritten. `nexus-journal`
/// hands every `to_local_string` through this, so one hook localises the whole app's dates.
pub fn localise_date(text: String) -> String {
    if !is_russian() {
        return text;
    }
    let mut out = text;
    for (english, russian) in DATE_WORDS {
        out = replace_word(&out, english, russian);
    }
    out
}

/// `text` with whole words `from` replaced by `to`: "Mar" in "Marker" is left alone.
fn replace_word(text: &str, from: &str, to: &str) -> String {
    let mut out = String::with_capacity(text.len());
    let mut rest = text;
    while let Some(position) = rest.find(from) {
        let end = position + from.len();
        let before = rest[..position].chars().next_back().is_none_or(|c| !c.is_alphanumeric());
        let after = rest[end..].chars().next().is_none_or(|c| !c.is_alphanumeric());
        if before && after {
            out.push_str(&rest[..position]);
            out.push_str(to);
        } else {
            out.push_str(&rest[..end]);
        }
        rest = &rest[end..];
    }
    out.push_str(rest);
    out
}

/// An amount the way Russian writes it, for `widgets::short_credits`: «1,87 млрд кр.», «458,6 млн кр.».
pub fn short_credits(v: i64) -> String {
    let a = v.unsigned_abs() as f64;
    let sign = if v < 0 { "−" } else { "" };
    let number = |value: f64, decimals: usize| format!("{value:.decimals$}").replace('.', ",");
    // No «кр.»: a compact figure sits in a column that says credits, and the word would not fit beside a
    // long number in the narrow ship list.
    if a >= 1e9 {
        format!("{sign}{} млрд", number(a / 1e9, 2))
    } else if a >= 1e6 {
        format!("{sign}{} млн", number(a / 1e6, 1))
    } else if a >= 1e4 {
        format!("{sign}{} тыс.", number(a / 1e3, 0))
    } else {
        format!("{sign}{} кр.", nexus_data::names::group_digits(v))
    }
}

/// The Russian rows of the items catalog: the game's own wording for commodities, materials and modules,
/// harvested from the journal (`tools/i18n/harvest_items.py`).
const ITEMS: &str = include_str!("../../../locales/items-ru.tsv");

fn items() -> &'static HashMap<&'static str, &'static str> {
    static ITEMS_ROWS: OnceLock<HashMap<&'static str, &'static str>> = OnceLock::new();
    ITEMS_ROWS.get_or_init(|| {
        let mut rows = HashMap::new();
        for line in ITEMS.lines() {
            let line = line.trim_end();
            if line.is_empty() || line.starts_with('#') {
                continue;
            }
            if let Some((english, russian)) = line.split_once(char::from(9))
                && !english.is_empty() && !russian.is_empty()
            {
                rows.insert(english, russian);
            }
        }
        rows
    })
}

/// The game's own Russian name for an item (a commodity, a material, a module), or the English name the
/// database and EDDN use while the catalog has no row for it: a name is a display, never a key.
pub fn item(english: &str) -> &str {
    if is_russian()
        && let Some(row) = items().get(english).copied()
    {
        return row;
    }
    english
}


/// The Russian text for this English one, or the English text when the catalog has no row for it.
pub fn t(english: &'static str) -> &'static str {
    if is_russian() { rows().plain.get(english).copied().unwrap_or(english) } else { english }
}

/// Which of the three Russian forms a number takes: 1 прыжок, 2 прыжка, 5 прыжков (and 21 прыжок,
/// 11 прыжков — the teens are the exception that catches most first attempts).
///
/// `tr!` writes a `match` over this for every `#plural` row, and passes the count it was given.
#[allow(dead_code)] // reached through the `tr!` expansions of the translated pages, and by the tests.
/// The Russian form of a counted template (`{} events`), if the catalog carries one.
pub fn counted(template: &str, n: i64) -> Option<&'static str> {
    rows().plural.get(template).map(|forms| forms[plural_index(n)])
}

pub fn plural_index(n: i64) -> usize {
    let n = n.unsigned_abs();
    let (last, teens) = (n % 10, n % 100);
    if last == 1 && teens != 11 {
        0
    } else if (2..=4).contains(&last) && !(12..=14).contains(&teens) {
        1
    } else {
        2
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use nexus_i18n_macros::tr;

    /// The tests share one global language, so the ones that change it take this lock for their whole body:
    /// a language is a process-wide setting, and switching it twice under one lock would deadlock.
    static LANGUAGE: std::sync::Mutex<()> = std::sync::Mutex::new(());

    fn lock() -> std::sync::MutexGuard<'static, ()> {
        LANGUAGE.lock().unwrap_or_else(|poisoned| poisoned.into_inner())
    }

    fn russian() {
        force(Language::Russian);
    }

    fn english() {
        force(Language::English);
    }

    #[test]
    fn a_missing_row_falls_back_to_english() {
        let _language = lock();
        russian();
        assert_eq!(t("A string the catalog cannot have"), "A string the catalog cannot have");
        english();
    }

    #[test]
    fn english_never_reads_the_catalog() {
        // Whatever the catalog holds, English is what the code says: the pages' own tests rely on it.
        let _language = lock();
        english();
        assert_eq!(t("Language"), "Language");
    }

    #[test]
    fn the_catalog_translates_its_rows() {
        let _language = lock();
        russian();
        assert_eq!(t("Language"), "Язык");
        english();
        assert_eq!(t("Language"), "Language");
    }

    #[test]
    fn a_template_takes_its_numbers_in_both_languages() {
        let _language = lock();
        english();
        assert_eq!(tr!("{} jumps flown", 5), "5 jumps flown", "English until Russian is asked for");
        russian();
        assert_eq!(tr!("{} jumps flown", 5), "5 прыжков пройдено");
        assert_eq!(tr!("{} jump", 1), "1 прыжок");
        assert_eq!(tr!("{} jump", 3), "3 прыжка");
        assert_eq!(tr!("{} jump", 5), "5 прыжков");
        assert_eq!(tr!("{} jump", 21), "21 прыжок", "the 21 form, past the teens' exception");
        assert_eq!(tr!("{} jump", 11), "11 прыжков");
        english();
        assert_eq!(tr!("{} jump", 5), "5 jump");
    }

    #[test]
    fn a_template_keeps_its_format_specs() {
        let _language = lock();
        russian();
        assert_eq!(tr!("{:.1} ly", 12.34), "12.3 св. лет");
        english();
        assert_eq!(tr!("{:.1} ly", 12.34), "12.3 ly");
    }

    #[test]
    fn plural_forms_follow_the_russian_rule() {
        assert_eq!(plural_index(1), 0);
        assert_eq!(plural_index(21), 0);
        assert_eq!(plural_index(101), 0);
        assert_eq!(plural_index(2), 1);
        assert_eq!(plural_index(4), 1);
        assert_eq!(plural_index(0), 2);
        assert_eq!(plural_index(5), 2);
        assert_eq!(plural_index(11), 2);
        assert_eq!(plural_index(12), 2);
        assert_eq!(plural_index(111), 2);
        assert_eq!(plural_index(1_000_021), 0);
        assert_eq!(plural_index(-3), 1, "a count can be negative (a deficit) and still needs its form");
    }

    /// The format placeholders of a row, in order: `{}`, `{:.2}`, `{name}`. A translation that drops,
    /// adds or reorders one produces a wrong line at run time, so the catalog is checked as a whole here.
    fn placeholders(text: &str) -> Vec<String> {
        let mut out = Vec::new();
        let mut chars = text.char_indices().peekable();
        while let Some((start, ch)) = chars.next() {
            if ch != '{' {
                continue;
            }
            if chars.peek().is_some_and(|(_, next)| *next == '{') {
                chars.next();
                continue;
            }
            let end = text[start..].find('}').map(|i| start + i).unwrap_or(text.len());
            out.push(text[start..=end.min(text.len() - 1)].to_string());
            while let Some((i, _)) = chars.peek() {
                if *i <= end {
                    chars.next();
                } else {
                    break;
                }
            }
        }
        out
    }

    #[test]
    fn every_row_keeps_its_placeholders_and_its_text() {
        for line in CATALOG.lines() {
            let line = line.strip_suffix('\n').unwrap_or(line);
            if line.trim().is_empty() || (line.starts_with('#') && !line.starts_with("#plural\t")) {
                continue;
            }
            let fields: Vec<&str> = line.trim_start_matches("#plural\t").split('\t').collect();
            assert!(fields.len() >= 2, "a row needs an English and a Russian side: {line:?}");
            let english = fields[0];
            assert!(!english.trim().is_empty(), "an empty English side: {line:?}");
            for &russian in &fields[1..] {
                assert!(!russian.trim().is_empty(), "an empty Russian side: {line:?}");
                assert_eq!(
                    placeholders(english),
                    placeholders(russian),
                    "a translation must keep the placeholders of {english:?}: {russian:?}"
                );
                assert_ne!(english, russian, "a row that changes nothing is noise, not a translation");
            }
        }
    }

    #[test]
    fn the_items_catalog_is_loaded() {
        // The items table ships with the app; a commodity the game prints in Russian has its row.
        assert_eq!(items().get("Tritium").copied(), Some("Тритий"));
        assert!(items().len() > 250, "commodities, materials and modules: {}", items().len());
    }

    #[test]
    fn the_catalog_is_not_empty() {
        let rows = rows();
        assert!(rows.plain.len() + rows.plural.len() >= 4, "the rows ship with the app");
    }
}
