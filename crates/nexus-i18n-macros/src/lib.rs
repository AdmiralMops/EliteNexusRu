//! `tr!("{} jumps flown", n)`: a translated format string.
//!
//! The macro runs while the app is compiled, not while it runs: it reads `locales/ru.tsv`, finds the row whose
//! English side is the template it was given, and writes out Rust that chooses at run time, so **Settings ›
//! Language switches without a restart** while `format!` still receives a literal:
//!
//! ```ignore
//! tr!("{} jumps flown", n)
//! // if crate::i18n::is_russian() { format!("{} прыжков пройдено", n) } else { format!("{} jumps flown", n) }
//!
//! tr!("{} jump", n)
//! // match crate::i18n::plural_index(n) {
//! //     0 => format!("{} прыжок", n), 1 => format!("{} прыжка", n), 2 => format!("{} прыжков", n),
//! // }
//! ```
//!
//! A template with no Russian row is written out as its English `format!` alone, so an unfinished catalog is
//! safe. A `#plural` row is chosen by the number: **the first argument is the count**, which is what the
//! Russian form depends on.
//!
//! The expansion names `crate::i18n`, the app's own module: the macro is for this crate's interface text, not
//! for a library that other crates would call.

use proc_macro::{TokenStream, TokenTree};
use std::collections::HashMap;
use std::sync::OnceLock;

/// A translated format string: `tr!("{} jumps flown", n)`.
#[proc_macro]
pub fn tr(input: TokenStream) -> TokenStream {
    let tokens: Vec<TokenTree> = input.into_iter().collect();
    let Some(TokenTree::Literal(literal)) = tokens.first().cloned() else {
        panic!("tr!: the first argument is the English template as a string literal");
    };
    let english = unescape(&literal.to_string())
        .unwrap_or_else(|| panic!("tr!: not a plain string literal: {literal}"));

    let args = split_args(&tokens[1..]);
    let args_text = args.iter().map(|arg| arg.to_string()).collect::<Vec<_>>().join(", ");

    let catalog = catalog();
    if let Some(forms) = catalog.plural.get(english.as_str()) {
        let Some(first) = args.first() else {
            panic!("tr!: the plural row {english:?} needs its count as the first argument");
        };
        let first = first.to_string();
        return format!(
            "if crate::i18n::is_russian() {{ match crate::i18n::plural_index(({first}) as i64) {{                  0 => format!({}, {args_text}),                  1 => format!({}, {args_text}),                  _ => format!({}, {args_text})              }} }} else {{ format!({}, {args_text}) }}",
            quote_str(&forms[0]),
            quote_str(&forms[1]),
            quote_str(&forms[2]),
            quote_str(english.as_str()),
        )
        .parse()
        .expect("tr!: the plural branches are valid Rust");
    }

    let russian = catalog.plain.get(english.as_str()).map(String::as_str).unwrap_or(english.as_str());
    if args.is_empty() && !english.contains('{') {
        // Nothing to fill: the row itself is the string, the same answer `t` gives at run time.
        return quote_str(russian).parse().expect("tr!: a string literal");
    }
    if args.is_empty() {
        // Inline captures (`"{n} jumps"`): the names are in scope where the macro expands, so both branches
        // can be plain `format!` calls with no argument list.
        return format!(
            "if crate::i18n::is_russian() {{ format!({}) }} else {{ format!({}) }}",
            quote_str(russian),
            quote_str(english.as_str()),
        )
        .parse()
        .expect("tr!: the two branches are valid Rust");
    }
    format!(
        "if crate::i18n::is_russian() {{ format!({}, {args_text}) }} else {{ format!({}, {args_text}) }}",
        quote_str(russian),
        quote_str(english.as_str()),
    )
    .parse()
    .expect("tr!: the two branches are valid Rust")
}

/// Splits the macro's arguments at their top-level commas, dropping the comma that follows the template.
fn split_args(tokens: &[TokenTree]) -> Vec<TokenStream> {
    let rest = match tokens.first() {
        None => return Vec::new(),
        Some(TokenTree::Punct(punct)) if punct.as_char() == ',' => &tokens[1..],
        Some(other) => panic!("tr!: expected a comma after the template, found {other}"),
    };
    let mut out = Vec::new();
    let mut current: Vec<TokenTree> = Vec::new();
    for token in rest {
        if let TokenTree::Punct(punct) = token
            && punct.as_char() == ','
        {
            out.push(current.drain(..).collect());
            continue;
        }
        current.push(token.clone());
    }
    if !current.is_empty() {
        out.push(current.into_iter().collect());
    }
    out
}

struct Catalog {
    plain: HashMap<String, String>,
    plural: HashMap<String, [String; 3]>,
}

/// The Russian rows of `locales/ru.tsv`, read once per rustc process: the app has thousands of `tr!` calls.
fn catalog() -> &'static Catalog {
    static ROWS: OnceLock<Catalog> = OnceLock::new();
    ROWS.get_or_init(|| {
        let mut catalog = Catalog { plain: HashMap::new(), plural: HashMap::new() };
        let Some(path) = catalog_path() else { return catalog };
        let Ok(text) = std::fs::read_to_string(&path) else { return catalog };
        for line in text.lines() {
            let line = line.trim_end_matches('\r');
            if line.trim().is_empty() || (line.starts_with('#') && !line.starts_with("#plural\t")) {
                continue;
            }
            if let Some(rest) = line.strip_prefix("#plural\t") {
                let forms: Vec<&str> = rest.split('\t').collect();
                if let [english, one, few, many] = forms[..]
                    && !english.is_empty() && !one.is_empty() && !few.is_empty() && !many.is_empty()
                {
                    catalog.plural.insert(english.to_string(), [one.to_string(), few.to_string(), many.to_string()]);
                }
                continue;
            }
            if let Some((english, russian)) = line.split_once('\t')
                && !english.is_empty() && !russian.is_empty()
            {
                catalog.plain.insert(english.to_string(), russian.to_string());
            }
        }
        catalog
    })
}

/// `locales/ru.tsv` above the crate being compiled: `crates/nexus-app` sits two levels under the root.
fn catalog_path() -> Option<std::path::PathBuf> {
    let manifest = std::env::var("CARGO_MANIFEST_DIR").ok()?;
    let mut dir = std::path::Path::new(&manifest);
    loop {
        let candidate = dir.join("locales").join("ru.tsv");
        if candidate.is_file() {
            return Some(candidate);
        }
        dir = dir.parent()?;
    }
}

/// A Rust string literal for `text`, escaped by the standard library's own `Debug` for `str`.
fn quote_str(text: &str) -> String {
    format!("{text:?}")
}

/// The value of a Rust string literal's source text (`"a\nb"`, `r"a\b"`, `r#"a"#`).
fn unescape(source: &str) -> Option<String> {
    if let Some(rest) = source.strip_prefix('r') {
        let hashes = rest.len() - rest.trim_start_matches('#').len();
        let body = rest[hashes..].strip_prefix('"')?;
        let body = body.strip_suffix(&"#".repeat(hashes))?.strip_suffix('"')?;
        return Some(body.to_string());
    }
    let body = source.strip_prefix('"')?.strip_suffix('"')?;
    let mut out = String::with_capacity(body.len());
    let mut chars = body.chars();
    while let Some(c) = chars.next() {
        if c != '\\' {
            out.push(c);
            continue;
        }
        match chars.next()? {
            'n' => out.push('\n'),
            't' => out.push('\t'),
            'r' => out.push('\r'),
            '0' => out.push('\0'),
            '\\' => out.push('\\'),
            '"' => out.push('"'),
            '\'' => out.push('\''),
            'x' => {
                let hex: String = chars.by_ref().take(2).collect();
                out.push(char::from(u8::from_str_radix(&hex, 16).ok()?));
            }
            'u' => {
                if chars.next()? != '{' {
                    return None;
                }
                let mut hex = String::new();
                for c in chars.by_ref() {
                    if c == '}' {
                        break;
                    }
                    hex.push(c);
                }
                out.push(char::from_u32(u32::from_str_radix(&hex, 16).ok()?)?);
            }
            // A line continuation (`\` before a newline) and unknown escapes: keep the character.
            other => out.push(other),
        }
    }
    Some(out)
}
