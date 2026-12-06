"""Shared reading of the code's text and the catalog's rows: used by `extract.py`, `validate.py` and `wrap.py`.

The code is read as text, not as a syntax tree: comments, character literals and raw strings are skipped so a
`"` inside a comment never starts a literal, and every literal keeps the offset it was found at, which is what
`wrap.py` needs to put `t(...)` around it without rewriting the file.

Two lists matter:
  * `TEXT_FNS` — the functions that draw text (egui's, and the app's own widgets). A literal in their arguments
    is text a commander reads; a literal anywhere else is a key, a JSON field, a log line or a test datum.
  * `SKIP` — where text is not the interface's: the AI agents' tool descriptions (the language model reads
    them), the MCP server, the third-party winit backport, and the tooling itself.
"""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Directories whose `.rs` files hold no interface text.
SKIP = ("third-party/", "tools/", "site/")

# Files inside `crates/` whose strings are not the interface's: the AI agents' JSON is read by a model, and the
# MCP server's strings are protocol, not prose.
SKIP_FILES = ("ai_tools", "mcp", "layout_dump")

# The functions whose arguments are drawn. Matching is on the last segment of the call path, so `ui.label`,
# `egui::Label::new` and `widgets::card` all count.
TEXT_FNS = {
    # egui
    "label", "small", "strong", "weak", "heading", "heading_muted", "hyperlink", "monospace", "code",
    "button", "selectable_label", "selectable_value", "radio_value", "checkbox", "toggle",
    "on_hover_text", "on_hover_ui", "tooltip", "menu_button", "text",
    # the app's widgets (widgets.rs, pages/kit.rs) and the settings rows
    "card", "group", "banner", "banner_with", "info_banner", "progress_banner", "state_banner",
    "empty", "empty_with", "primary_button", "badge", "footnote", "results_note", "hint", "notice",
    "note", "warning", "header", "subhead", "chip", "pill", "link", "segmented", "tabs", "discardable",
    "settings_card", "row", "stacked", "switch", "figure_row", "figure", "field", "kv", "value",
    "caption", "title", "subtitle", "combo", "combo_row", "text_button", "icon_button", "paragraph",
    # the app's own text helpers that take a list or a label and draw it
    "points", "subhead", "labelled", "callout", "kv_line", "meter", "status_dot", "figure", "figure_row",
    "th", "th_sort", "badge", "badge_wrap", "copy_button", "tabs", "page_tabs", "segmented", "chip_toggle",
    "disclosure", "tab_texts", "pill", "choice", "choices", "empty_state",
}

# `Label::new`, `RichText::new`: the owner decides, because `String::new` draws nothing.
NEW_FAMILIES = {"Label", "RichText", "Button", "Checkbox", "CollapsingHeader", "Window", "TextEdit", "Link"}

# Where an expression ends: past these the literal is not an argument of a drawn call.
STOP = set(";{}=}")

CALL_PATH = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)*([.][A-Za-z_][A-Za-z0-9_]*)?")


def rust_files(root=ROOT):
    """Every first-party `.rs` file, in a stable order."""
    out = []
    for dirpath, dirs, files in os.walk(os.path.join(root, "crates")):
        dirs[:] = [d for d in dirs if d not in ("target", "third-party")]
        rel_dir = os.path.relpath(dirpath, root).replace("\\", "/") + "/"
        if any(rel_dir.startswith(skip) for skip in SKIP):
            continue
        for name in sorted(files):
            if not name.endswith(".rs"):
                continue
            path = os.path.join(dirpath, name)
            if any(skip in path.replace("\\", "/") for skip in SKIP_FILES):
                continue
            out.append(path)
    return sorted(out)


def unescape(text):
    """A literal's value, as Rust reads it: escaped quotes become quotes, escaped newlines newlines.

    The catalog is keyed by the value the program sees at run time, not by the source text.
    """
    if chr(92) not in text:
        return text
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c != chr(92) or i + 1 >= n:
            out.append(c)
            i += 1
            continue
        nxt = text[i + 1]
        simple = {'n': chr(10), 't': chr(9), 'r': chr(13), '0': chr(0), chr(92): chr(92), '"': '"', "'": "'"}
        if nxt in simple:
            out.append(simple[nxt])
            i += 2
            continue
        if nxt == 'u' and i + 2 < n and text[i + 2] == '{':
            end = text.find('}', i + 3)
            if end != -1:
                try:
                    out.append(chr(int(text[i + 3:end], 16)))
                except ValueError:
                    out.append(text[i:end + 1])
                i = end + 1
                continue
        if nxt == 'x' and i + 3 < n:
            try:
                out.append(chr(int(text[i + 2:i + 4], 16)))
                i += 4
                continue
            except ValueError:
                pass
        out.append(nxt)
        i += 2
    return "".join(out)


def literals(source):
    """Every string literal as `(text, start, end, line)`, skipping comments and character literals.

    `start` is the offset of the opening quote and `end` the offset just past the closing one, so the
    literal's own source text is `source[start:end]`: `wrap.py` puts `t(...)` around exactly that, escapes
    and all, instead of rewriting the string.
    """
    out = []
    i, n, line = 0, len(source), 1
    while i < n:
        c = source[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c == "/" and i + 1 < n and source[i + 1] == "/":
            while i < n and source[i] != "\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and source[i + 1] == "*":
            i += 2
            depth = 1
            while i < n and depth:
                if source[i] == "\n":
                    line += 1
                if source[i:i + 2] == "/*":
                    depth += 1
                    i += 2
                    continue
                if source[i:i + 2] == "*/":
                    depth -= 1
                    i += 2
                    continue
                i += 1
            continue
        if c == '"':
            offset = i
            i += 1
            buf = []
            while i < n:
                ch = source[i]
                if ch == "\\" and i + 1 < n and source[i + 1] == chr(10):
                    # A line continuation: Rust drops the newline and the next line's leading space.
                    i += 2
                    while i < n and source[i] in " 	":
                        i += 1
                    continue
                if ch == "\\" and i + 1 < n:
                    buf.append(ch)
                    buf.append(source[i + 1])
                    i += 2
                    continue
                if ch == '"':
                    i += 1
                    break
                if ch == "\n":
                    line += 1
                buf.append(ch)
                i += 1
            out.append((unescape("".join(buf)), offset, i, line))
            continue
        if c == "r" and i + 1 < n and source[i + 1] in '#"':
            j = i + 1
            hashes = 0
            while j < n and source[j] == "#":
                hashes += 1
                j += 1
            if j < n and source[j] == '"':
                offset = i
                j += 1
                term = '"' + "#" * hashes
                end = source.find(term, j)
                if end == -1:
                    end = n
                text = source[j:end]
                out.append((text, offset, end + len(term), line))
                line += text.count("\n")
                i = end + len(term)
                continue
            i += 1
            continue
        if c == "'":
            # A character literal is skipped whole; a lifetime (`'a`) is not one and is simply stepped over.
            m = re.match(r"'(\\.|[^\\'])'", source[i:i + 6])
            if m:
                i += m.end()
                continue
            i += 1
            continue
        i += 1
    return out


def without_tests(source):
    """The file up to its `#[cfg(test)]` module: test data is never the interface's text."""
    cut = source.find("#[cfg(test)]")
    return source if cut == -1 else source[:cut]


def _call_path(source, index):
    """The path (`ui.label`, `format`, `g.row`) whose `(` is at `index`, and where it starts."""
    j = index - 1
    while j >= 0 and source[j].isspace():
        j -= 1
    end = j + 1
    while j >= 0 and (source[j].isalnum() or source[j] in "_:.!"):
        j -= 1
    return source[j + 1:end], j + 1


def text_call(source, offset):
    """The call whose argument this literal is, stepping over `format!`-style macros around it.

    `ui.label("x")`, `widgets::card(ui, "x", ...)` and `ui.label(format!("{} jumps", n))` all answer with the
    drawing call (`ui.label` / `widgets::card`); a literal that is a key, a struct field or a `let` binding
    answers with "" — see `is_text_call`.
    """
    i = offset - 1
    depth = 0
    budget = 600
    while i >= 0 and budget:
        budget -= 1
        c = source[i]
        if c == ")":
            depth += 1
            i -= 1
            continue
        if c == "(":
            if depth:
                depth -= 1
                i -= 1
                continue
            path, start = _call_path(source, i)
            if not path:
                return ""
            # A macro (`format!`, `write!`) and the translation itself (`t`, `tr!`) are transparent: the
            # text belongs to the call that shows it.
            if path.endswith("!") or re.split(r"[.:]", path)[-1] == "t":
                i = start - 1
                continue
            return path
        if depth == 0 and c in STOP:
            return ""
        i -= 1
    return ""


def is_text_call(call):
    """Whether a call path draws its argument: `Label::new` yes, `String::new` no."""
    if not call:
        return False
    parts = re.split(r"[.:]", call)
    tail = parts[-1]
    if tail == "new":
        return len(parts) >= 2 and parts[-2] in NEW_FAMILIES
    return tail.lower() in TEXT_FNS


def prose(text):
    """Whether a literal reads as prose a commander could see, as opposed to a key, path, or format fragment."""
    if not (2 <= len(text) <= 400):
        return False
    if not re.search(r"[A-Za-z]", text) or not re.search(r"[a-z]", text):
        return False
    if re.match(r"^[a-z0-9_./:-]+$", text):
        return False
    if text.startswith(("http://", "https://", "/", "\\")):
        return False
    if re.search(r"\.(rs|json|toml|png|svg|md|csv|ttf|lock)$", text):
        return False
    # `RichText`, `FSDJump`: an identifier, not a word. `Display`, `Fleet`, `Market` are the page names, and a
    # single capital is what makes the difference.
    if re.match(r"^[A-Z][A-Za-z0-9]*$", text) and len(re.findall(r"[A-Z]", text)) > 1:
        return False
    # A single word is a label when it is capitalised (`Buy`, `Display`, `Fleet`); lower case is a key
    # (`blackmarket`, `vista`, `fsd`).
    if " " not in text and not re.search(r"[.!?:]$", text) and not text[:1].isupper():
        return False
    return True


PLACEHOLDER = re.compile(r"(?<!\{)\{([^{}]*)\}(?!\})")


def placeholders(text):
    """The `{}` / `{:.2}` / `{name}` holes of a format string, in order."""
    return PLACEHOLDER.findall(text)


def catalog_rows(path):
    """`(english, [russian forms], line number)` for every row of a catalog file."""
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or (line.startswith("#") and not line.startswith("#plural\t")):
            continue
        plural = line.startswith("#plural\t")
        fields = line[len("#plural\t"):].split("\t") if plural else line.split("\t")
        yield fields[0], fields[1:], number
